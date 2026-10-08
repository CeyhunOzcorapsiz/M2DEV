# Büyük revizyon görevleri

Kaynak: [kullanıcı onaylı plan](../../design/OVERHAUL_PLAN.md). Eski faz sırasının yerini alır.

Her paket ayrı main tabanlı Ready PR; bağımlı paket önceki merge/review bitmeden başlamaz. Temizlik-1 ilk uygulamadır. Hiçbir canlı kabul kutusu otomatik işaretlenmez.

| Sıra | Görev | Durum |
|---|---|---|
| 0 | [Temizlik-1](00-temizlik-1.md) | Uygulanıyor; review/canlı kabul açık |
| 1 | [Temizlik-2](01-temizlik-2.md) | Bekliyor |
| 2 | [Ayarlar](02-ayarlar.md) | Bekliyor |
| 3 | [Envanter](03-envanter.md) | Bekliyor |
| 4 | [Mühür Kasası](04-muhur-kasasi.md) | Bekliyor |
| 5 | [Mühür motoru](05-muhur-motoru.md) | Bekliyor |
| 6 | [Göksel Yazıtlar](06-yazitlar.md) | Bekliyor |
| 7 | [Zanaat Rotası](07-zanaat.md) | Bekliyor |
| 8 | [İçerik](08-icerik.md) | Bekliyor |
| 9 | [Grafik ve dünya](09-grafik-dunya.md) | Bekliyor |
| 10 | [Sosyal ve QoL](10-sosyal-qol.md) | Bekliyor |
| 11 | [Live-ops](11-live-ops.md) | Bekliyor |

## Uygulama notları ve açık mimari kararlar

- Planın rakip performansı/denge hakkındaki yorumları hipotezdir; tek video motor darboğazını veya sınıf dengesini kanıtlamaz. Kendi ölçümlerimiz kabul kanıtıdır.
- Kaynaktaki satır numaraları yön bulma ipucudur; hook uygularken güncel sembol/call-site doğrulanır.
- 007–012 eski migration rezervasyonları yeni envanter/DS sırasıyla çakışabilir. Yeni migration yazmadan Claude ile numara/bağımlılık tablosu uzlaştırılır; uygulanmış dosyalar değiştirilmez.
- Kaynakta Zanaat Rotası için §4.4 atfı Odak yazıtına çıkıyor; zanaat kapsamı sıra 7 ve §8 ile alınır.
- art_hud/art_vfx mevcut kanallarının yeni mühür sisteminde kullanılması, AGENTS tipli CG/GC zorunluluğuna göre taşınacaktır.
- xmas/lover/GuildWar işleyicileri hâlâ sunucu/native istemci tarafından çağrılıyor. Çağıranlar kaldırılmadan silinmez; Temizlik-2 ve lonca dönüşümüne bağımlılık kaydedilir.
- Planın başlangıç PR listesi tarihsel durumdur; her tur GitHub yeniden doğrulanır. #16 video analizi ve #17 Sistem Merkezi bağımsız mevcut PR olarak korunur.
- Ücretli servis/asset/ayar kullanılmaz. Orijinal tasarımda tanımlanmayan aura roll tavanları ve 16 ekolün tüm 6'lı ustalıkları, motor uygulamasından önce veri kataloğunda netleştirilir.
