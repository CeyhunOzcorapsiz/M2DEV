# -*- coding: utf-8 -*-
"""
seasondata.py — Ücretsiz Sezon Yolculuğu Veri Kataloğu (D5.3)
30 Seviyeli tamamen ücretsiz, PvE ve içerik tamamlama odaklı sezon bileti.
Her seviye 1.000 Sezon DP gerektirir. Pay-to-win ödül içermez.
"""

SEASON_NUMBER = 1
SEASON_TITLE = "Kadim Ejderhanın Uyanışı"
SEASON_DURATION_DAYS = 30
MAX_TIER = 30
EXP_PER_TIER = 1000

SEASON_TIERS = [
    {"tier": 1, "name": "Çırak Yolculuk Sandığı", "count": 1, "icon": "50187", "type": "SANDIK", "desc": "Yolculuğa yeni başlayanlar için temel malzeme paketi."},
    {"tier": 2, "name": "Cesaret Pelerini (x50)", "count": 50, "icon": "70038", "type": "TÜKETİM", "desc": "Çevredeki tüm yaratıkları üzerine çeken savaş pelerini."},
    {"tier": 3, "name": "Kutsama Kağıdı (x5)", "count": 5, "icon": "25040", "type": "YÜKSELTME", "desc": "Eşya yükseltmede kırılmayı önleyen kutsal rulo."},
    {"tier": 4, "name": "Mor İksir (Büyük x50)", "count": 50, "icon": "27102", "type": "İKSİR", "desc": "+60 Hareket hızı sağlayan iksir."},
    {"tier": 5, "name": "Prestij Unvanı: 'Gezgin'", "count": 1, "icon": "title", "type": "UNVAN", "desc": "İsim üzerinde taşınabilir 'Gezgin' unvanı açılır."},
    {"tier": 6, "name": "Efsun Nesnesi (x10)", "count": 10, "icon": "71084", "type": "EFSUN", "desc": "Ekipman bonuslarını yeniden belirleyen sihirli küre."},
    {"tier": 7, "name": "Geçit Bileti (x5)", "count": 5, "icon": "71095", "type": "GİRİŞ", "desc": "Örümcek Zindanı ve özel katlara giriş bileti."},
    {"tier": 8, "name": "Arttırma Kağıdı (x5)", "count": 5, "icon": "71085", "type": "EFSUN", "desc": "Ekipmana yeni bonus slotu ekleyen parşömen."},
    {"tier": 9, "name": "Kritik Vuruş Şansı İksiri (x20)", "count": 20, "icon": "71044", "type": "İKSİR", "desc": "10 dakika boyunca +%20 Kritik vuruş şansı."},
    {"tier": 10, "name": "Prestij Rozeti: 'Ejder Gözcüsü'", "count": 1, "icon": "badge", "type": "ROZET", "desc": "Sezon Seviye 10 hatıra rozeti."},
    {"tier": 11, "name": "Ruh Taşı (x3)", "count": 3, "icon": "50513", "type": "BECERİ", "desc": "Becerileri Grand Master'dan Perfect Master'a yükseltir."},
    {"tier": 12, "name": "Kadim Zanaat Cevheri (x10)", "count": 10, "icon": "craft", "type": "ZANAAT", "desc": "Merkez Şehir zanaat istasyonunda kullanılan nadir maden."},
    {"tier": 13, "name": "Efsun Nesnesi (x15)", "count": 15, "icon": "71084", "type": "EFSUN", "desc": "Bonus optimizasyonu için efsun paketi."},
    {"tier": 14, "name": "Tecrübe Yüzüğü (3 Saatlik)", "count": 1, "icon": "70005", "type": "YÜZÜK", "desc": "%50 İlave canavar tecrübesi sağlar."},
    {"tier": 15, "name": "Transmog: 'Çöl Bandanası'", "count": 1, "icon": "45005", "type": "KOZMETİK", "desc": "Gardıroba eklenebilen kalıcı çöl bandanası görünümü."},
    {"tier": 16, "name": "Büyülü Bakır (x3)", "count": 3, "icon": "25041", "type": "YÜKSELTME", "desc": "Yükseltmede eşyanın kalitesini korur."},
    {"tier": 17, "name": "Karanlık Mabed Anahtarı (x5)", "count": 5, "icon": "key", "type": "ZİNDAN", "desc": "Kadim geçit ve zindan kilitlerini açar."},
    {"tier": 18, "name": "Efsun Nesnesi (x20)", "count": 20, "icon": "71084", "type": "EFSUN", "desc": "Gelişmiş efsun paketi."},
    {"tier": 19, "name": "Delici Vuruş İksiri (x20)", "count": 20, "icon": "71045", "type": "İKSİR", "desc": "10 dakika boyunca +%20 Delici vuruş şansı."},
    {"tier": 20, "name": "Transmog: 'Ayasofya Zırhı'", "count": 1, "icon": "41011", "type": "KOZMETİK", "desc": "Gardıroba eklenebilen kalıcı Ayasofya zırhı görünümü."},
    {"tier": 21, "name": "Ruh Taşı (x5)", "count": 5, "icon": "50513", "type": "BECERİ", "desc": "Beceri ustalığı için ruh taşları."},
    {"tier": 22, "name": "Kutsama Küresi (x3)", "count": 3, "icon": "70024", "type": "EFSUN", "desc": "Eşyaya 5. bonus ekleme küresi."},
    {"tier": 23, "name": "Zanaat Usta Sandığı", "count": 1, "icon": "craft_box", "type": "SANDIK", "desc": "Nadir zanaat materyalleri içeren sandık."},
    {"tier": 24, "name": "Tecrübe Yüzüğü (10 Saatlik)", "count": 1, "icon": "70005", "type": "YÜZÜK", "desc": "%50 İlave tecrübe kazandıran yüzük."},
    {"tier": 25, "name": "Binek: 'Buz Ejderhası' (7 Gün)", "count": 1, "icon": "71122", "type": "BİNEK", "desc": "Buzullar diyarından fırlamış görkemli binek."},
    {"tier": 26, "name": "Efsun Nesnesi (x30)", "count": 30, "icon": "71084", "type": "EFSUN", "desc": "Büyük efsun paketi."},
    {"tier": 27, "name": "Kadim Mühür Parçası (x5)", "count": 5, "icon": "seal", "type": "MÜHÜR", "desc": "Mühür motorunda kullanılan kadim rün parçaları."},
    {"tier": 28, "name": "Kutsama Kağıdı (x20)", "count": 20, "icon": "25040", "type": "YÜKSELTME", "desc": "Büyük yükseltme paketi."},
    {"tier": 29, "name": "Gök Tanrısı Parşömeni", "count": 1, "icon": "71099", "type": "KUTSAL", "desc": "Yükseltme şansını belirgin şekilde artıran kadim kağıt."},
    {"tier": 30, "name": "Unvan & Aura: 'Kadim Ejder Fatihi'", "count": 1, "icon": "49004", "type": "EFSANEVİ", "desc": "Sezon 1 şampiyonlarına özel altın kanat aurası ve unvanı."},
]

DAILY_MISSIONS = [
    {"id": "d1", "name": "Metin Avcısı", "desc": "50 adet Metin Taşı yok et.", "target": 50, "exp": 200},
    {"id": "d2", "name": "Boss İnfazcısı", "desc": "3 adet Zindan veya Alan Bossu mağlup et.", "target": 3, "exp": 250},
    {"id": "d3", "name": "Keşif Tutkusu", "desc": "F5 Keşif Haritası ile 2 farklı bölge ziyaret et.", "target": 2, "exp": 150},
    {"id": "d4", "name": "Zindan Akını", "desc": "En az 1 zindanı başarıyla tamamla.", "target": 1, "exp": 250},
    {"id": "d5", "name": "Doğal Zenginlik", "desc": "20 adet Balık tut veya Maden çıkar.", "target": 20, "exp": 150},
    {"id": "d6", "name": "Pazar Çarkı", "desc": "1 eşya satışı yap veya satın alım gerçekleştir.", "target": 1, "exp": 100},
]

WEEKLY_MISSIONS = [
    {"id": "w1", "name": "Büyük Metin Kıyımı", "desc": "Hafta boyunca 300 Metin Taşı parçala.", "target": 300, "exp": 800},
    {"id": "w2", "name": "Zindan Maratonu", "desc": "10 kez zindan veya grup bossu tamamla.", "target": 10, "exp": 1000},
    {"id": "w3", "name": "Usta Avcı", "desc": "15 farklı boss canavarını alt et.", "target": 15, "exp": 800},
    {"id": "w4", "name": "Zanaatın Ustası", "desc": "Zanaat tezgahında 5 adet eşya üret veya yükselt.", "target": 5, "exp": 600},
]

def GetTierData(tier):
    if 1 <= tier <= len(SEASON_TIERS):
        return SEASON_TIERS[tier - 1]
    return None
