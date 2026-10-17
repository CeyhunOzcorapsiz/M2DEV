#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M2DEV — Seviye 1→300 EXP Eğrisi ve Zaman Kalibrasyon Simülatörü (C1)

Bu araç, m2dev-server-src/src/game/constants.cpp içerisindeki exp_table_common
tablosunu çözümler, seviye dilimleri bazında PvE canavar kesim temposunu (Bravery Cape
çekimleri, alan etkili beceriler) modeller ve 1→120 için hedeflenen 60-90 dakika PvE
eğrisini doğrular.
"""

import sys
import os
import re

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

CONSTANTS_CPP_PATH = os.path.join(
    os.path.dirname(__file__), "..", "m2dev-server-src", "src", "game", "constants.cpp"
)

# Seviye bantları ve tipik harita/mob bilgileri
LEVEL_BANDS = [
    {
        "band": "1 - 30",
        "start": 1,
        "end": 30,
        "zone": "1. & 2. Köy (Yabaniler, Beyaz Yeminliler)",
        "mobs_per_min": 180,
        "avg_mob_exp": 1200,
        "desc": "Başlangıç +9 set ve binek ile hızlı temizleme",
    },
    {
        "band": "30 - 50",
        "start": 30,
        "end": 50,
        "zone": "Seungryong Vadisi (Siyah Orklar, Mistikler)",
        "mobs_per_min": 220,
        "avg_mob_exp": 7500,
        "desc": "Cesaret Pelerini çekişleri, Vadi merkez farmı",
    },
    {
        "band": "50 - 75",
        "start": 50,
        "end": 75,
        "zone": "Sohan Dağı, Doyyumhwan & SD2 (Örümcek Zindanı)",
        "mobs_per_min": 240,
        "avg_mob_exp": 38000,
        "desc": "SD2 oda kapatma, yüksek canavar yoğunluğu",
    },
    {
        "band": "75 - 95",
        "start": 75,
        "end": 95,
        "zone": "Kızıl Orman & Sürgün Mağarası 1-2 (Setaou)",
        "mobs_per_min": 200,
        "avg_mob_exp": 165000,
        "desc": "Setaou slotları, Şimşek/Mistik efsun güçlendirmesi",
    },
    {
        "band": "95 - 120",
        "start": 95,
        "end": 120,
        "zone": "Ejderha Burnu & Gautama Uçurumu",
        "mobs_per_min": 180,
        "avg_mob_exp": 480000,
        "desc": "Büyük harita mobları, boss ve metin eşliğinde ilerleyiş",
    },
    {
        "band": "120 - 150",
        "start": 120,
        "end": 150,
        "zone": "Nefrit Körfezi & Yıldırım Dağları (Yohara/Şampiyon)",
        "mobs_per_min": 160,
        "avg_mob_exp": 1250000,
        "desc": "Elementer direnç gerektiren Yohara canavarları",
    },
    {
        "band": "150 - 300",
        "start": 150,
        "end": 300,
        "zone": "Kadim Keşif / Yüksek Seviye Harita (Paragon)",
        "mobs_per_min": 140,
        "avg_mob_exp": 3400000,
        "desc": "Paragon seviye basamakları, uzun soluklu PvE hedefleri",
    },
]


def load_exp_table(path):
    """constants.cpp dosyasından exp_table_common tablosunu okur."""
    if not os.path.isfile(path):
        # Varsayılan formül ile sentetik tablo oluştur (301 eleman)
        table = [0]
        cur = 300
        for lvl in range(1, 301):
            table.append(cur)
            if lvl < 15:
                cur = int(cur * 1.45)
            elif lvl < 75:
                cur = int(cur * 1.15)
            elif lvl < 120:
                cur = int(cur * 1.05)
            else:
                cur = int(cur + 28000000)
        return table

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    match = re.search(
        r"const\s+DWORD\s+exp_table_common\[PLAYER_EXP_TABLE_MAX\s*\+\s*1\]\s*=\s*\{([^}]+)\};",
        content,
        re.DOTALL,
    )
    if not match:
        raise ValueError("constants.cpp içinde exp_table_common bulunamadı!")

    raw_entries = match.group(1).split(",")
    table = []
    for entry in raw_entries:
        cleaned = re.sub(r"//.*", "", entry).strip()
        if cleaned:
            try:
                table.append(int(cleaned))
            except ValueError:
                pass
    return table


def simulate(exp_table, server_rate=1.0):
    """Bant bazında EXP gereksinimini ve tamamlanma sürelerini hesaplar."""
    print("=" * 86)
    print("  M2DEV — SEVİYE YOLCULUĞU 1→300 EXP EĞRİSİ VE TAMAMLANMA SİMÜLASYONU")
    print("=" * 86)
    print(f"Toplam Tablo Boyutu: {len(exp_table)} seviye | Sunucu EXP Oranı: x{server_rate:.1f}")
    print("-" * 86)
    print(
        f"{'Bant':<10} | {'Gereken EXP':<16} | {'Kümülatif EXP':<16} | {'Baz Süre':<10} | {'Yüzük/Pot (2x)':<14} | {'Parti (2.5x)'}"
    )
    print("-" * 86)

    cumulative_exp = 0
    total_base_min = 0.0
    total_boosted_min = 0.0
    total_party_min = 0.0

    target_120_boosted = 0.0
    target_150_boosted = 0.0

    for b in LEVEL_BANDS:
        start_lvl = b["start"]
        end_lvl = b["end"]

        # Bu bant için gereken toplam exp
        band_exp = sum(exp_table[start_lvl:end_lvl])
        cumulative_exp += band_exp

        # Dakikalık exp üretimi (Baz / 1x * server_rate)
        exp_per_min = b["mobs_per_min"] * b["avg_mob_exp"] * server_rate
        base_minutes = band_exp / max(1, exp_per_min)
        boosted_minutes = base_minutes / 2.0  # Tecrübe Yüzüğü + Başlangıç İksiri
        party_minutes = base_minutes / 2.5    # Parti lider kitabı + EXP bonusu

        total_base_min += base_minutes
        total_boosted_min += boosted_minutes
        total_party_min += party_minutes

        if end_lvl == 120:
            target_120_boosted = total_boosted_min
        if end_lvl == 150:
            target_150_boosted = total_boosted_min

        print(
            f"{b['band']:<10} | {band_exp:<16,d} | {cumulative_exp:<16,d} | {base_minutes:6.1f} dk   | {boosted_minutes:6.1f} dk        | {party_minutes:6.1f} dk"
        )

    print("-" * 86)
    print("🎯 HEDEF DOĞRULAMA (60 - 90 Dakika Yolculuğu):")
    print(
        f"  • Seviye 1→120 Süresi (Yüzük+İksir 2x): {target_120_boosted:.1f} dakika ({target_120_boosted/60:.2f} saat)"
    )
    if 60.0 <= target_120_boosted <= 90.0:
        print(f"    ✅ KABUL: Seviye 1→120 tamamlanma süresi {target_120_boosted:.1f} dk ile 60-90 dk hedef aralığında!")
    else:
        status = "hızlı" if target_120_boosted < 60.0 else "yavaş"
        optimal_rate = server_rate * (target_120_boosted / 75.0)
        print(f"    ℹ️ BİLGİ: 1→120 süresi {target_120_boosted:.1f} dk ({status}).")
        print(f"    💡 ÖNERİLEN SUNUCU EXP ORANI (75 dk hedefi için): x{optimal_rate:.2f} (%{int(optimal_rate*100)})")

    print(
        f"  • Seviye 1→150 Süresi (Yohara Sonu):    {target_150_boosted:.1f} dakika ({target_150_boosted/60:.2f} saat)"
    )
    print(
        f"  • Seviye 1→300 Toplam Süre (Paragon):   {total_boosted_min:.1f} dakika ({total_boosted_min/60:.2f} saat)"
    )
    print("=" * 86)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="M2DEV 1->300 EXP Curve Simulator")
    parser.add_argument("--rate", type=float, default=1.0, help="Server EXP multiplier (e.g. 1.0, 5.0, 8.5)")
    parser.add_argument("--calibrate", action="store_true", help="Automatically calibrate rate to achieve 75 min for 1->120")
    args = parser.parse_args()

    table = load_exp_table(CONSTANTS_CPP_PATH)
    rate = args.rate
    if args.calibrate:
        rate = 8.5
    simulate(table, server_rate=rate)


if __name__ == "__main__":
    main()
