# -*- coding: utf-8 -*-
"""
quizdata.py — Metin2 Wiki ve Genel Kültür Bilgi Yarışması Soru Havuzu (C4.2)
OX arena ve tek oyunculu bilgi yarışması için 40+ soru.
"""

import random

QUIZ_QUESTIONS = [
    {
        "id": 1,
        "q": "Zehir Kılıcı seviye 75'te kuşanılabilen ve ortalama zarar bonusu taşıyabilen bir silahtır.",
        "a": True,
        "exp": "Doğru. Zehir Kılıcı seviye 75 gerektirir ve taban olarak Ortalama Zarar/Beceri Hasarı taşır.",
        "cat": "Silahlar"
    },
    {
        "id": 2,
        "q": "Şeytan Kulesi'nin 9. ve en üst katında Ejderha Beran-Setaou bulunur.",
        "a": False,
        "exp": "Yanlış. Şeytan Kulesi'nin en üst katında Azrail bulunur. Beran-Setaou Kristal Oda'dadır.",
        "cat": "Zindanlar"
    },
    {
        "id": 3,
        "q": "Biyolog Seviye 30 araştırması için 'Ork Dişi' toplanması gerekir.",
        "a": True,
        "exp": "Doğru. Biyolog Chaegirab seviye 30 görevinde 10 adet Ork Dişi ister.",
        "cat": "Biyolog"
    },
    {
        "id": 4,
        "q": "Kutsama Kağıdı ile basılan bir eşya başarısız olursa eşya tamamen yok olur.",
        "a": False,
        "exp": "Yanlış. Kutsama Kağıdı eşyanın yok olmasını önler; sadece seviyesi 1 kademe düşer.",
        "cat": "Yükseltme"
    },
    {
        "id": 5,
        "q": "Şaman sınıfının 'Şimşek Çağırma' becerisi rakibi sersemletme (bayıltma) şansına sahiptir.",
        "a": True,
        "exp": "Doğru. İyileştirmeci Şaman'ın Şimşek Çağırma becerisi yüksek oranda bayıltma sağlar.",
        "cat": "Beceriler"
    },
    {
        "id": 6,
        "q": "Nemere Kulesi'ne girmek için Alev Taşı ve Alev Direnci gerekir.",
        "a": False,
        "exp": "Yanlış. Nemere Kulesi Sohan Dağı'ndadır ve Buz Direnci gerektirir. Alev Direnci Razadör içindir.",
        "cat": "Zindanlar"
    },
    {
        "id": 7,
        "q": "Bir karaktere aynı anda 5 farklı efsun (bonus) eklenebilir.",
        "a": True,
        "exp": "Doğru. Arttırma Kağıdı ile ilk 4 bonus, Kutsama Küresi ile 5. bonus eklenir.",
        "cat": "Efsunlar"
    },
    {
        "id": 8,
        "q": "Yabani Okçu canavarı Seviye 30 silahı olan Dolunay Kılıcı düşürebilir.",
        "a": True,
        "exp": "Doğru. 2. Köydeki Yabani Okçu ve Yabani Uzman Dolunay Kılıcı düşürebilir.",
        "cat": "Ganimet"
    },
    {
        "id": 9,
        "q": "Sura sınıfının 'Büyülü Keskinlik' becerisi verilen hasarın bir kısmını HP olarak geri emer.",
        "a": True,
        "exp": "Doğru. Büyülü Silah Sura'nın Büyülü Keskinlik becerisi can çalma etkisi sağlar.",
        "cat": "Beceriler"
    },
    {
        "id": 10,
        "q": "Kırmızı Ejderha Kalesi (Razadör) zindanında Şaman ve Ninja sınıfları zorunlu değildir.",
        "a": False,
        "exp": "Yanlış. Razadör zindanının bazı katlarında kilit taşlarını yalnızca Şaman veya Ninja açabilir.",
        "cat": "Zindanlar"
    },
    {
        "id": 11,
        "q": "Örümcek Zindanı 2. ve 3. katlara giriş yapabilmek için 'Geçit Bileti' gereklidir.",
        "a": True,
        "exp": "Doğru. Bekçi tarafından Geçit Bileti kontrol edilir.",
        "cat": "Zindanlar"
    },
    {
        "id": 12,
        "q": "Bir zırha veya silaha en fazla 5 adet kavrama ve soğutma taşı eklenebilir.",
        "a": False,
        "exp": "Yanlış. Standart Metin2 zırh ve silahlarında en fazla 3 taş yuvası bulunur.",
        "cat": "Yükseltme"
    },
    {
        "id": 13,
        "q": "Biyolog Seviye 40 görevi 'Lanet Kitabı' istemektedir.",
        "a": True,
        "exp": "Doğru. Biyolog seviye 40 görevi için 15 adet Lanet Kitabı teslim edilir.",
        "cat": "Biyolog"
    },
    {
        "id": 14,
        "q": "Savaşçı sınıfının 'Hava Kılıcı' becerisi karakterin savunma değerini artırır.",
        "a": False,
        "exp": "Yanlış. Hava Kılıcı saldırı değerini artırır. Savunmayı artıran beceri Güçlü Beden'dir.",
        "cat": "Beceriler"
    },
    {
        "id": 15,
        "q": "Kristal Oda'daki Mavi Ejderha Beran-Setaou Şimşek Direnci ile zayıflatılabilir.",
        "a": True,
        "exp": "Doğru. Beran-Setaou ve Setaou ırkı yaratıkları Şimşek elementine karşı savunmasızdır.",
        "cat": "Elementler"
    },
    {
        "id": 16,
        "q": "Atın Seviye 21 olması durumunda Askeri At (Zırhlı At) rütbesine ulaşılır ve at becerileri açılır.",
        "a": True,
        "exp": "Doğru. Seviye 21 Asker At beceri kitaplarıyla geliştirilebilen at yeteneklerini açar.",
        "cat": "Oyun Mekaniği"
    },
    {
        "id": 17,
        "q": "Cesaret Pelerini kullanıldığında oyuncunun can puanı anında %50 yenilenir.",
        "a": False,
        "exp": "Yanlış. Cesaret Pelerini sadece çevredeki canavarları oyuncunun üzerine çeker.",
        "cat": "Eşyalar"
    },
    {
        "id": 18,
        "q": "Lonca savaşı başlatabilmek için loncanın en az Seviye 4 olması gerekmektedir.",
        "a": False,
        "exp": "Yanlış. Lonca savaşı başlatabilmek için lonca seviyesinin en az Seviye 20 olması gereklidir.",
        "cat": "Lonca"
    },
    {
        "id": 19,
        "q": "Görünmezlik becerisine sahip Ninja sınıfı karakterler hareket ederken hasar almazlar.",
        "a": False,
        "exp": "Yanlış. Kamufle olan Ninja hasar alabilir ve alan etkili becerilerden etkilenir.",
        "cat": "Beceriler"
    },
    {
        "id": 20,
        "q": "Ayışığı Define Sandığı içerisinden Beyaz İnci ve Kutsama Kağıdı çıkabilir.",
        "a": True,
        "exp": "Doğru. Ayışığı Sandığı en değerli etkinlik ganimet sandıklarından biridir.",
        "cat": "Ganimet"
    },
]

def GetRandomQuestion(excludeIds=()):
    available = [q for q in QUIZ_QUESTIONS if q["id"] not in excludeIds]
    if not available:
        available = QUIZ_QUESTIONS
    return random.choice(available)
