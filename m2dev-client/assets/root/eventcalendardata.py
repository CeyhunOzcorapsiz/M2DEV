# -*- coding: utf-8 -*-
"""
eventcalendardata.py — Haftalık ve Özel Etkinlik Takvimi Veri Kataloğu (C4.1)
Veri güdümlü haftalık etkinlik programı, aktif etkinlik hesaplayıcı ve geri sayım.
"""

import time

WEEKDAY_NAMES = [
    ("Pazartesi", "Monday"),
    ("Salı", "Tuesday"),
    ("Çarşamba", "Wednesday"),
    ("Perşembe", "Thursday"),
    ("Cuma", "Friday"),
    ("Cumartesi", "Saturday"),
    ("Pazar", "Sunday"),
]

WEEKLY_SCHEDULE = {
    0: [  # Pazartesi
        {
            "id": "e_mon_1",
            "title": "Ayışığı Define Sandığı Drobu",
            "start": "18:00",
            "end": "22:00",
            "start_hour": 18,
            "end_hour": 22,
            "type": "DROP",
            "desc": "Tüm seviye haritalarındaki canavarlardan Ayışığı Define Sandığı düşme şansı açılır.",
            "rewards": "Ayışığı Sandığı (Efsun, İnciler, Kutsama)",
            "icon": "box",
        },
    ],
    1: [  # Salı
        {
            "id": "e_tue_1",
            "title": "Cevher & Zanaat Şöleni",
            "start": "19:00",
            "end": "23:00",
            "start_hour": 19,
            "end_hour": 23,
            "type": "MESLEK",
            "desc": "Madencilik kazma hızı %50 artar; cevher işleme başarı şansı ve zanaat verimi katlanır.",
            "rewards": "x2 Damar Verimi, Kusursuz Cevherler",
            "icon": "mine",
        },
    ],
    2: [  # Çarşamba
        {
            "id": "e_wed_1",
            "title": "Çift Boss & Zindan Sandığı Drobu",
            "start": "20:00",
            "end": "23:00",
            "start_hour": 20,
            "end_hour": 23,
            "type": "ZİNDAN",
            "desc": "Şeytan Kulesi, Katakomb, Kristal Oda ve Nemere bossları çift sandık düşürür.",
            "rewards": "2x Azrail Sandığı, 2x Beran-Setaou Sandığı",
            "icon": "boss",
        },
    ],
    3: [  # Perşembe
        {
            "id": "e_thu_1",
            "title": "Altıgen Hediye Paketi Drobu",
            "start": "18:00",
            "end": "22:00",
            "start_hour": 18,
            "end_hour": 22,
            "type": "DROP",
            "desc": "Metin taşları parçalandığında ekstra Altıgen Hediye Paketi düşer.",
            "rewards": "Cesaret Pelerini, Efsun Nesnesi, Büyülü Bakır",
            "icon": "box",
        },
    ],
    4: [  # Cuma
        {
            "id": "e_fri_1",
            "title": "Bereketli Balıkçılık & İnci Gecesi",
            "start": "19:00",
            "end": "00:00",
            "start_hour": 19,
            "end_hour": 24,
            "type": "MESLEK",
            "desc": "Sulardan Altın Sudak ve İstiridye çıkma şansı ikiye katlanır. İnci çıkarma şansı artar.",
            "rewards": "Altın Balık, Beyaz/Mavi/Kankırmızı İnci",
            "icon": "fish",
        },
    ],
    5: [  # Cumartesi
        {
            "id": "e_sat_1",
            "title": "%50 EXP & Yang Hafta Sonu Festivali",
            "start": "14:00",
            "end": "22:00",
            "start_hour": 14,
            "end_hour": 22,
            "type": "BONUS",
            "desc": "Tüm sunucuda canavarlardan kazanılan Tecrübe ve Yang miktarı %50 oranında artar.",
            "rewards": "+%50 EXP Bonusu, +%50 Yang Düşüşü",
            "icon": "exp",
        },
        {
            "id": "e_sat_2",
            "title": "Zindan LFG Takım Bonusu",
            "start": "20:00",
            "end": "23:00",
            "start_hour": 20,
            "end_hour": 23,
            "type": "LFG",
            "desc": "Grup Bulucu (LFG) ile kurulan zindan takımlarına +%15 ekstra hasar ve drop bonusu.",
            "rewards": "LFG Prestij Rozeti, Ekstra Zindan Drobu",
            "icon": "group",
        },
    ],
    6: [  # Pazar
        {
            "id": "e_sun_1",
            "title": "Büyük OX Bilgi Yarışması",
            "start": "16:00",
            "end": "18:00",
            "start_hour": 16,
            "end_hour": 18,
            "type": "YARIŞMA",
            "desc": "OX Haritasında Metin2 genel kültürü ve wiki soruları. Son hayatta kalanlara kozmetik ödüller.",
            "rewards": "OX Şampiyonu Unvanı, Efsanevi Kozmetik Sandık",
            "icon": "ox",
        },
        {
            "id": "e_sun_2",
            "title": "Dünya Bossu Kaos İstilası",
            "start": "19:00",
            "end": "22:00",
            "start_hour": 19,
            "end_hour": 22,
            "type": "BOSS",
            "desc": "Seonghwa ve Yongbi Çölü merkezine devasa Kadim Ejderha ve Çöl Lordu iner; ortak ganimet.",
            "rewards": "Paylaşımlı Mühür Parçası, Kadim Rünler",
            "icon": "boss",
        },
    ],
}

def GetCurrentDayEvents():
    lt = time.localtime()
    wday = lt.tm_wday  # 0=Monday, 6=Sunday
    return WEEKLY_SCHEDULE.get(wday, [])

def GetEventsForDay(dayIndex):
    return WEEKLY_SCHEDULE.get(dayIndex % 7, [])

def GetActiveAndNextEvent():
    lt = time.localtime()
    wday = lt.tm_wday
    curHour = lt.tm_hour
    curMin = lt.tm_min
    curTotalMin = curHour * 60 + curMin

    todayEvents = WEEKLY_SCHEDULE.get(wday, [])
    active = None
    nextEv = None

    for ev in todayEvents:
        startMin = ev["start_hour"] * 60
        endMin = ev["end_hour"] * 60
        if startMin <= curTotalMin < endMin:
            active = ev
            break
        elif curTotalMin < startMin:
            if nextEv is None or startMin < nextEv["start_hour"] * 60:
                nextEv = ev

    return active, nextEv
