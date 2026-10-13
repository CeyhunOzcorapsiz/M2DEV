"""Mühür motoru denge simülatörü (Revizyon 05, plan §5.4).

Reads CoreDamage/BaseCap from m2dev-server-src/src/common/emblem_rules.h so the model never
drifts from the server numbers, then estimates each school's *engine* damage (on top of the
legacy skills, which are identical per class) over 60 s in four PvE scenarios.

The model is deliberately simple and every assumption is listed in ASSUMPTIONS; it is a
ranking aid, not a promise. Acceptance (task 05): every school is top 3 in at least one
scenario. Usage: python tools/emblem_sim.py [--feed 0..5] [--pieces 1..6] [--markdown]
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RULES = ROOT / "m2dev-server-src/src/common/emblem_rules.h"
NAMES = ["Kızıl Tempo", "Rüzgâr Çemberi", "Fay Hattı", "Demir Nöbet", "Gölge Eş", "Toksin Simyası",
         "Avcı Gözü", "Tuzakçı", "Hayalet Kılıç", "Borç Mührü", "Kor Halkası", "Ruh Kafesi",
         "Ejderha Nefesi", "Muska Ağı", "Fırtına Yükü", "Yaşam Akımı"]
# name: (targets, seconds, stationary 0..1, boss-like main target, party size)
SCENARIOS = {
    "boss": (1, 60, 1.0, True, 1),
    "boss_mobile": (1, 60, 0.4, True, 1),  # a boss whose telegraphs keep you moving
    "metin": (7, 30, 1.0, True, 1),        # a stone plus six adds
    "pack": (8, 60, 0.8, False, 1),
    "wide": (15, 60, 0.6, False, 1),
    "burst": (8, 6, 1.0, False, 1),
    "moving": (8, 60, 0.3, False, 1),
    "tank": (6, 60, 1.0, False, 1),        # incoming pressure; mitigation counts
    "party_boss": (1, 60, 1.0, True, 4),
}
ASSUMPTIONS = {
    "base": 1000, "trigger_cooldown_s": 8.0, "tempo_hit_rate": 0.8, "wind_catch_rate": 0.7,
    "defence_over_att": 0.6, "party_dps_over_own": 3.0, "debt_recorded_per_mark_s": 2.0,
    "incoming_hits_per_s": 1.5, "incoming_hit_over_base": 0.5,
}
def load_rules():
    text = RULES.read_text(encoding="utf-8")
    block = text[text.index("CoreDamage[SchoolCount]"):]
    block = block[:block.index("};")]
    damage = [(int(a), int(b)) for a, b in re.findall(r"\{(\d+),(\d+)\}", block)]
    caps = [int(v) for v in re.search(r"BaseCap\[SchoolCount\]=\{([^}]*)\}", text).group(1).split(",")]
    scale = [int(v) for v in re.search(r"SkillScale\[SchoolCount\]=\{([^}]*)\}", text).group(1).split(",")]
    assert len(damage) == 16 and len(caps) == 16 and len(scale) == 16, "emblem_rules.h layout changed"
    hunter = int(re.search(r"HunterArrowBps=(\d+)", text).group(1))
    return damage, caps, scale, hunter

def lerp(lo, hi, feed):
    return lo + (hi - lo) * min(feed, 5) // 5

def simulate(feed, pieces):
    damage, caps, scale, hunter = load_rules()
    a = ASSUMPTIONS
    base = a["base"]
    mastery, small = pieces >= 6, pieces >= 3
    focus = 1 + lerp(800, 1500, feed) / 10000 if pieces >= 2 else 1.0
    extra = (2 if feed >= 3 else 1) if pieces >= 4 else 0
    def core(i):
        return lerp(*damage[i], feed) / 10000 * base * focus
    def cap(i):
        return caps[i] + (1 if small else 0)
    def skill(i, bps=None):  # "% of the skill hit" effects scale from the trigger skill (SkillScale)
        return (core(i) if bps is None else bps / 10000 * base * focus) * scale[i] / 10000
    out = {}
    for name, (n, T, still, bossy, party) in SCENARIOS.items():
        cd = a["trigger_cooldown_s"] * (1 - (lerp(1000, 2000, feed) / 10000 if pieces >= 5 else 0))
        casts = max(1.0, T / cd) if T >= cd else 1.0     # an opener is always available
        area = lambda limit, share=1.0: max(1.0, min(limit + extra, n * share))
        cc = 0.0 if bossy and n == 1 else 1.0               # crowd control value on non-bosses
        incoming = T * a["incoming_hits_per_s"] * (2 if name == "tank" else 1)
        mitig = lambda v: v * (1.0 if name == "tank" else 0.0)
        row = []
        # 0 Tempo: three timed presses per cast; twin every cap stacks; 4th wave on 3/3.
        presses = casts * 3 * a["tempo_hit_rate"]
        v = presses * skill(0) * (1 + min(n, 2) / 2 / cap(0))
        if mastery: v += casts * a["tempo_hit_rate"] ** 3 * skill(0, 6000)
        row.append(v)
        # 1 Wind: line out and back; a catch refunds 40% of the cooldown; moving play helps.
        wind_casts = casts / (1 - 0.4 * a["wind_catch_rate"]) * (1 + (a["wind_catch_rate"] if mastery else 0))
        row.append(wind_casts * area(8, 0.4) * (core(1) + lerp(5000, 7000, feed) / 10000 * base * focus) * (0.6 + 0.4 * (1 - still)))
        # 2 Fault: two casts per detonation, max 2 wave hits per target; needs a stable spot.
        det = max(1.0, casts / 2)
        v = det * area(8, 0.5) * 2 * skill(2) * (0.5 + 0.5 * still)
        if mastery: v += det * 0.3 * area(8, 0.3) * skill(2, 15000)
        row.append(v)
        # 3 Iron Guard: charges from real hits taken while Güçlü Beden is up; tank value = release.
        stacks = min(cap(3), max(1.0, incoming / casts * 0.4))
        v = casts * stacks * core(3) * a["defence_over_att"] * area(8, 0.35)
        row.append(v + mitig(stacks * casts * base * 0.2))
        # 4 Shadow Double: the double repeats 50%; pincer when flanked (60%); slow on mobs.
        shadows = 2 if mastery else 1
        row.append(casts * (shadows * skill(4, 5000) + 0.6 * skill(4) * (1 + 0.15 * (shadows - 1))) * (1 + 0.1 * cc) * (0.5 + 0.5 * still))  # shadows stay put
        # 5 Toxin: a reaction every second cast; K+C explosion dominant; copies on mastery.
        reacts = max(1.0, casts / 2) * area(8, 0.5)
        v = reacts * skill(5) * 0.7 * (1.5 if mastery and n > 1 else 1) * (1 + 0.1 * cc)
        row.append(v)
        # 6 Hunter: standing still builds Odak; extra arrows 25% each; pierce 50%.
        focus_stacks = cap(6) * still
        v = casts * (focus_stacks * hunter / 10000 * base * focus + (0.5 * base * focus if n > 1 else 0)) * (1.4 if mastery else 1)
        row.append(v)
        # 7 Trapper: 1..3 traps per cast, each hits up to 6 nearby; slow; poor while kiting fast.
        traps = 1 + feed // 2
        row.append(casts * traps * core(7) * area(6, 0.4) * (1.5 if mastery else 1) * (0.6 + 0.4 * still) * (1 + 0.1 * cc))
        # 8 Phantom: one copy per cast (two with Büyülü Keskinlik half the time).
        v = casts * 1.5 * skill(8)
        if mastery: v += casts * skill(8, 3000) * area(8, 0.6)
        row.append(v)
        # 9 Debt: repays 20-30% of the damage dealt to marked targets for 6 s.
        marked = min(cap(9) + extra, n)
        own = a["debt_recorded_per_mark_s"] * base * 6 * (1.0 if n == 1 else 0.5)
        row.append(casts * marked * own * lerp(*damage[9], feed) / 10000 * (1.3 if mastery and n > 1 else 1))
        # 10 Ember: 10 ticks per ring on targets standing in it + a consume explosion.
        inside = area(12, 0.5 * (0.5 + 0.5 * still))
        ring = 10 * core(10) * 0.5 + core(10) / lerp(*damage[10], feed) * lerp(15000, 22000, feed) * 0.5
        row.append(min(casts, T / 5) * ring * inside * (1.4 if mastery else 1))
        # 11 Soul Cage: spirits persist 10 s and are replaced on recast: spirit-seconds = T.
        spirits = min(cap(11) + (1 if mastery else 0), 1 + feed // 2 + (1 if mastery else 0))
        empowered = 1.0 + 0.3 * (incoming > 0)
        row.append(spirits * min(T, casts * 10) * core(11) * 0.35 * empowered * (1.3 if mastery and n > 1 else 1) + mitig(incoming * 0.1 * base))
        # 12 Breath: up to 5 ember stacks per marked target, burst in a cone every second cast.
        v = max(1.0, casts / 2) * 5 * skill(12) * area(10, 0.5) * 0.8
        if mastery and n > 1: v *= 1.3
        row.append(v)
        # 13 Charm: three charmed targets span a field; never on a lone boss.
        row.append(0.0 if n < 3 else T * 2 * core(13) * area(12, 0.35) * 0.35 * (1.5 if mastery else 1))
        # 14 Storm: overload on 3+ charges, stun on non-bosses, chain on mastery.
        charged = min(n, 4)
        row.append(max(1.0, casts / 2) * charged * skill(14) * (1.5 if mastery and n > 1 else 1) * (1 + 0.2 * cc) * (1.6 if n == 1 else 1))
        # 15 Life Current: charge from linked allies' damage, discharged as damage or shields.
        allies = party - 1
        stored = T * base * 6 * (allies * a["party_dps_over_own"] / 3 + 0.4) * lerp(*damage[15], feed) / 10000
        row.append(stored * (1 + 0.03 * allies * (1 if mastery else 0)) + mitig(stored * 0.5))
        out[name] = row
    return out

def report(feed, pieces, markdown):
    data = simulate(feed, pieces)
    ranks = {name: sorted(range(16), key=lambda i: -row[i]) for name, row in data.items()}
    top3 = {i: [name for name, order in ranks.items() if i in order[:3]] for i in range(16)}
    lines = []
    if markdown:
        lines.append(f"| Ekol | " + " | ".join(SCENARIOS) + " | İlk 3 |")
        lines.append("|---|" + "---|" * (len(SCENARIOS) + 1))
    for i in range(16):
        cells = [f"{data[name][i]:,.0f}" for name in SCENARIOS]
        if markdown:
            lines.append(f"| {i} {NAMES[i]} | " + " | ".join(cells) + f" | {', '.join(top3[i]) or '—'} |")
        else:
            lines.append(f"{i:2} {NAMES[i]:16} " + " ".join(f"{c:>10}" for c in cells) + "  top3: " + (",".join(top3[i]) or "-"))
    missing = [NAMES[i] for i in range(16) if not top3[i]]
    lines.append(("\n" if markdown else "") + ("Her ekol en az bir senaryoda ilk 3'te." if not missing else "İlk 3'e giremeyen: " + ", ".join(missing)))
    return "\n".join(lines), missing

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feed", type=int, default=5)
    ap.add_argument("--pieces", type=int, default=6)
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--check", action="store_true", help="exit 1 when a school is never top 3")
    args = ap.parse_args()
    text, missing = report(args.feed, args.pieces, args.markdown)
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    return 1 if args.check and missing else 0

if __name__ == "__main__":
    sys.exit(main())
