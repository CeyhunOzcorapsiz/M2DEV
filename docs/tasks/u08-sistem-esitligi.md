# U08 — Sistem eşitliği

Durum: **planlandı**
Branch: henüz açılmadı
Bağımlılık: U07 merge

## Kapsam

Unity istemcisinde eski istemcideki tüm temel sistemlerin eşitlenmesi:
- Envanter (genişletilmiş düzen, Malzeme Deposu, Hesap Deposu)
- Posta Kutusu
- Zanaat Rotası (K4)
- Mühür Kasası (K20) tam UI
- Parti sistemi
- Zindan akışı (K17)
- Katalog ve tooltip
- Offline Pazar

## Kabul

- [ ] Her özellik gerçek sunucu verisiyle çalışıyor
- [ ] Kayıt (save/load) her özellikte test edilmiş
- [ ] Paket dupe testleri geçmiş
- [ ] Eski istemci eşitlik tablosu %100 tamamlanmış

## PR #86 review düzeltmesi — uygulanan dilim

Bu PR protokol/model temeli ve zindan HUD alıcısını içerir; %100 sistem eşitliği veya tamamlanmış Unity ekranları değildir. Yukarıdaki kabul kutuları açık kalır.

- MaterialStorage isteği üretim alanlarıyla 21 bayt: deposit tüm stack/cell, withdraw vnum+amount; AccountStorage 19 bayt: withdraw kalıcı item id. Hedef hücreyi sunucu seçer, sequence tekrar kullanılmaz. Hesap deposu 180 hücredir.
- Achievements 0x03E0/0x03E1, MarketHistory 0x03B0/0x03B1 olarak gerçek başlıklara uyar. Üretimde olmayan GC InventorySort ve DevTestLab sabitleri kaldırıldı.
- Mühür kategori aralıkları üretim gibi 0–5 School, 6–8 Oath, 9–12 Memory, 13 Companion. Core/support rolü, alt sınıf, kilit ve maliyet için sunucu kararı gereklidir; yerel önizleme eşitleme değildir.
- Craft sonucu pity'yi yerel artırmaz/sıfırlamaz. Yalnız doğrulanmış sunucu değerini alan adapter günceller; veri gelmedikçe UI bilinmiyor gösterir. Mevcut sunucuda bu Unity adaptörüne bağlanacak tipli pity snapshot paketi bulunmadığı için canlı pity ekranı henüz tamamlanmadı; chat command ile taklit edilmedi.
- Gerçek GC zindan HUD, GameEngine'den controller'a iletilir, geçersiz durum reddedilir ve kopuşta temizlenir.
- Gerçek pazar tahsilat adaptörü gelmeden yerel kazançlar alınmış işaretlenmez; UI tahsilatı kapalıdır.

Doğrulama: 44 .NET test, netstandard2.1 derlemesi, gerçek C++ başlıklarından wire/offset testi ve C#/C++ header karşılaştırması (2 CTest) geçti. Üretim DB ile Unity depo/posta/pazar uçtan uca akışı, gerçek UI render ve oyun içi denemeler çalıştırılmadı. Bu parçaların GC yanıt/sequence ve reconnect entegrasyonu ayrıca tamamlanmalı.
