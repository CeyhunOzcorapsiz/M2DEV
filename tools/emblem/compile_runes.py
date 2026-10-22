"""Rune circle catalogue (K29) -> m2dev-server-src/src/common/rune_table.h.

    python tools/emblem/compile_runes.py           write the table
    python tools/emblem/compile_runes.py --check   fail if the table is stale or the catalogue invalid

The trigger, signal and action vocabularies are read from common/rune_types.h, so a catalogue
entry can only name a mechanic the server knows. Params are positional per action (ACTION_PARAMS);
the generated header exposes their indices as Rune::P::<action>_<param>.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "docs/design/runes/catalog.json"
TYPES = ROOT / "m2dev-server-src/src/common/rune_types.h"
TABLE = ROOT / "m2dev-server-src/src/common/rune_table.h"
CLIENT = ROOT / "m2dev-client/assets/root/runedata.py"

ACTION_PARAMS = {
    "burn": ("duration", "coef"),
    "burn_spread": ("radius",),
    "chain": ("targets", "range", "coef"),
    "chain_spark_return": ("max",),
    "repeat": ("delay", "coef"),
    "repeat_second_target": ("range",),
    "orb": ("duration", "sp"),
    "orb_magnet": ("radius",),
    "burst": ("radius", "push", "coef"),
    "burst_stun": ("duration",),
    "haste": ("duration", "move"),
    "mist_cloud": ("duration", "radius", "dodge"),
    "dagger": ("hits", "coef"),
    "dagger_jump": ("range",),
    "pull": ("radius", "range"),
    "pull_expose": ("duration", "taken"),
    "shield": ("duration", "max_hp"),
    "shield_retort": ("coef",),
    "split_hit": ("targets", "coef"),
    "channel_wave": ("length", "width", "coef"),
    "ring": ("duration", "radius", "slow", "essence"),
}


def vocabulary(name):
    match = re.search(r"//\s*%s names:\s*(.+)" % name, TYPES.read_text(encoding="utf-8"))
    if not match:
        raise SystemExit("rune_types.h has no '%s names' list" % name)
    return match.group(1).split()


def camel(name):
    return "".join(part.capitalize() for part in name.split("_"))


def fail(errors):
    for error in errors:
        print("catalog:", error, file=sys.stderr)
    raise SystemExit(1)


def validate(catalog):
    triggers, signals, actions = vocabulary("trigger"), vocabulary("signal"), vocabulary("action")
    whens = vocabulary("emit_when")
    errors, ids, keys = [], set(), set()
    for name in ACTION_PARAMS:
        if name not in actions:
            errors.append("ACTION_PARAMS names unknown action %s" % name)
    for rune in catalog["runes"]:
        tag = "rune %s" % rune.get("key", rune.get("id"))
        if rune["id"] in ids or rune["key"] in keys:
            errors.append(tag + ": duplicate id or key")
        ids.add(rune["id"])
        keys.add(rune["key"])
        if not 0 < rune["id"] <= catalog_span(catalog):
            errors.append(tag + ": id outside the vnum range")
        if not rune.get("tr") or not rune.get("en"):
            errors.append(tag + ": needs tr and en names")
        effects = [("action", rune.get("action"), rune.get("params", {}))]
        if "awaken" in rune:
            effects.append(("awaken", rune["awaken"].get("action"), rune["awaken"].get("params", {})))
        for label, action, params in effects:
            if action not in ACTION_PARAMS:
                errors.append("%s: %s '%s' has no implementation" % (tag, label, action))
                continue
            extra = set(params) - set(ACTION_PARAMS[action])
            missing = set(ACTION_PARAMS[action]) - set(params)
            if extra or missing:
                errors.append("%s: %s params extra=%s missing=%s" % (tag, label, sorted(extra), sorted(missing)))
            for key, value in params.items():
                if not isinstance(value, int) or value < 0 or value > 2_000_000_000:
                    errors.append("%s: %s param %s must be a non-negative int" % (tag, label, key))
        if rune.get("skill_rune"):
            for field in ("trigger", "need", "emit", "awaken"):
                if field in rune:
                    errors.append(tag + ": skill runes reshape a skill only (no %s)" % field)
            continue
        if rune.get("trigger") not in triggers or rune["trigger"] == "none":
            errors.append(tag + ": unknown trigger %s" % rune.get("trigger"))
        if rune.get("trigger") == "signal":
            if rune.get("need") not in signals or rune["need"] == "none":
                errors.append(tag + ": signal trigger needs a signal")
            if not 1 <= rune.get("count", 0) <= 20:
                errors.append(tag + ": count must be 1..20")
        elif "need" in rune or "count" in rune:
            errors.append(tag + ": need/count only for signal triggers")
        if rune.get("emit", "none") not in signals:
            errors.append(tag + ": unknown emit %s" % rune.get("emit"))
        if rune.get("emit_when", "always") not in whens:
            errors.append(tag + ": unknown emit_when")
        if not 0 <= rune.get("icd", 0) <= 60000:
            errors.append(tag + ": icd 0..60000 ms")
        if "awaken" not in rune:
            errors.append(tag + ": circle runes need an awaken mechanic")
    # Every signal someone emits should have a consumer, and the other way round.
    emitted = {r.get("emit") for r in catalog["runes"] if r.get("emit")}
    needed = {r.get("need") for r in catalog["runes"] if r.get("need")}
    for signal in sorted(needed - emitted):
        errors.append("signal %s is needed but nothing emits it" % signal)
    for signal in sorted(emitted - needed):
        errors.append("signal %s is emitted but nothing consumes it" % signal)
    return errors


def catalog_span(catalog):
    return 999 if catalog.get("vnum_base") == 300000 else 0


def effect_source(action, params):
    if not action:
        return "{Action::None,{}}"
    values = [str(params.get(name, 0)) for name in ACTION_PARAMS[action]]
    return "{Action::%s,{%s}}" % (camel(action), ",".join(values))


def generate(catalog):
    lines = [
        "#pragma once",
        "// Generated by tools/emblem/compile_runes.py from docs/design/runes/catalog.json; do not edit.",
        '#include "rune_types.h"',
        "namespace Rune {",
        "namespace P {",
    ]
    for action, names in ACTION_PARAMS.items():
        lines.append("constexpr uint8_t " + ",".join("%s_%s=%d" % (action, name, i) for i, name in enumerate(names)) + ";")
    lines += ["}", "constexpr Def Defs[]={"]
    for rune in catalog["runes"]:
        awaken = rune.get("awaken", {})
        lines.append("    {%d,\"%s\",Trigger::%s,Signal::%s,%d,%d,Signal::%s,EmitWhen::%s,%s,%s,%s}," % (
            rune["id"], rune["key"],
            camel(rune.get("trigger", "none")), camel(rune.get("need", "none")), rune.get("count", 0),
            rune.get("icd", 0), camel(rune.get("emit", "none")), camel(rune.get("emit_when", "always")),
            "true" if rune.get("skill_rune") else "false",
            effect_source(rune.get("action"), rune.get("params", {})),
            effect_source(awaken.get("action"), awaken.get("params", {}))))
    lines += ["};", "constexpr uint16_t DefCount=sizeof(Defs)/sizeof(Defs[0]);", "}", ""]
    return "\n".join(lines)


def generate_client(catalog):
    """Display data for the client window (names, signals, texts); the server stays the authority."""
    lines = ["# -*- coding: utf-8 -*-",
             "# Generated by tools/emblem/compile_runes.py from docs/design/runes/catalog.json; do not edit.",
             "VNUM_BASE = %d" % catalog["vnum_base"],
             "RUNES = {"]
    for rune in sorted(catalog["runes"], key=lambda r: r["id"]):
        awaken = rune.get("awaken", {})
        entry = {
            "key": rune["key"], "tr": rune["tr"], "en": rune["en"], "skill": bool(rune.get("skill_rune")),
            "trigger": rune.get("trigger", "none"), "need": rune.get("need", "none"), "count": rune.get("count", 0),
            "emit": rune.get("emit", "none"), "emit_when": rune.get("emit_when", "always"), "icd": rune.get("icd", 0),
            "desc_tr": rune.get("desc_tr", ""), "desc_en": rune.get("desc_en", ""),
            "awaken_tr": awaken.get("desc_tr", ""), "awaken_en": awaken.get("desc_en", ""),
        }
        lines.append("    %d: %r," % (rune["id"], entry))
    lines += ["}", ""]
    return "\n".join(lines)


def main():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    errors = validate(catalog)
    if errors:
        fail(errors)
    outputs = ((TABLE, generate(catalog)), (CLIENT, generate_client(catalog)))
    if "--check" in sys.argv:
        for path, text in outputs:
            current = path.read_text(encoding="utf-8") if path.exists() else ""
            if current != text:
                raise SystemExit("%s is stale: run python tools/emblem/compile_runes.py" % path.name)
        print("rune catalog ok (%d runes)" % len(catalog["runes"]))
        return
    for path, text in outputs:
        path.write_text(text, encoding="utf-8", newline="\n")
        print("wrote %s" % path.relative_to(ROOT))


if __name__ == "__main__":
    main()
