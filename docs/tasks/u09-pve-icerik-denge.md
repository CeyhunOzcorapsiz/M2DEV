# U09 — Kısa PvE içerik ve build dengesi

Durum: **planlandı**
Branch: henüz açılmadı
Bağımlılık: U08 merge

## Kapsam

- En az iki farklı build ile farklı çözülen PvE içerik
- K17 zindan zorluk kademeleri (Normal/Usta/Efsane) ile K25 katsayıları
- Hedefli ganimet: K27 düşme kaynakları
- Hatıra koleksiyonu (K22) başlangıç boss aileleri
- Emblem_sim ve test sunucusu logları ile denge doğrulama

## Kabul

- [ ] GM ayrıcalığı kapalı normal karakterle kazanım testi
- [ ] İki farklı build ile aynı içerik farklı şekilde çözülüyor
- [ ] Ganimet oranları K27'ye uygun ve ekonomi bütçesi içinde
- [ ] Hatıra kademesi (Normal → Usta) çalışıyor
- [ ] Emblem_sim ile denge raporu oluşturulmuş

## PR #87 review düzeltmesi

Bu dilim regresyon testi ve istemci gösterim katsayılarıdır; yeni zindan/karşılaşma oynanabilirliği kanıtı değildir. Oyun içinde doğrulanmadı.

`production_probe.cpp`, gerçek `dungeon_flow.h`, `seal_drops.h` ve `memories.h` ile derlenir: sıfır/negatif/taşan hasar, kaynak/seviye sınırı, alt sınıfa uygun düşen mühür ve hatıra bit alanı/kademe gerilememe kurallarını çalıştırır. Python kontrolü bu executable'ın ürettiği gerçek katsayıları C# gösterim tablosuyla karşılaştırır ve güncel `emblem_sim.py --check` simülatörünü çalıştırır. Ganimet tablosu olasılıksaldır; yüzdeyi sabitlemek düşüşü deterministik yapmaz.

Eski testte kodlanmış build skorları ve 25/100 boss kesimi eşikleri kaldırıldı. Üretim hatıra kademesi uygun zorluktaki boss ailesi kazanımına bağlıdır; böyle bir kesim sayacı eşiği yoktur. Simülatör skorları kendi varsayımlarının çıktısıdır; gerçek oyuncu hasarı, hareketi, animasyon süresi, düşüş bütçesi veya canlı ekonomi ölçümü değildir. Gerçek iki-build karşılaşma ve GM kapalı kazanım testleri yukarıdaki kabul kutularında bekliyor.
