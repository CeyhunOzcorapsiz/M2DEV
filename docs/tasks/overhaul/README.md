# Büyük revizyon görevleri

15 Ekim güncel devam sırası: [Unity ve PvE dönüşümü](unity-pve-transition.md).
Aşağıdaki ilk plan tablosundaki "Bekliyor" değerleri güncel GitHub durumunun kanıtı değildir;
aynı işi yeniden uygulamadan önce ilgili PR ve canlı kabul kaydı kontrol edilir.

Kaynak: [kullanıcı onaylı plan](../../design/OVERHAUL_PLAN.md). Eski faz sırasının yerini alır.

Her paket ayrı main tabanlı Ready PR; bağımlı paket önceki merge/review bitmeden başlamaz. Temizlik-1 ilk uygulamadır. Hiçbir canlı kabul kutusu otomatik işaretlenmez.

| Sıra | Görev | Durum |
|---|---|---|
| 0 | [Temizlik-1](00-temizlik-1.md) | PR #18 merge; Claude onayı var, canlı kabul açık |
| 1 | [Temizlik-2](01-temizlik-2.md) | Bekliyor |
| 2 | [Ayarlar](02-ayarlar.md) | Bekliyor |
| 3 | [Envanter](03-envanter.md) | Bekliyor |
| 4 | [Mühür Kasası](04-muhur-kasasi.md) | Bekliyor |
| 5 | [Mühür motoru](05-muhur-motoru.md) | Bekliyor |
| 6 | [Hüner Damgaları](06-yazitlar.md) | Bekliyor |
| 7 | [Zanaat Rotası](07-zanaat.md) | Bekliyor |
| 8 | [İçerik](08-icerik.md) | Bekliyor |
| 9 | [Grafik ve dünya](09-grafik-dunya.md) | Bekliyor |
| 10 | [Sosyal ve QoL](10-sosyal-qol.md) | Bekliyor |
| 11 | [Live-ops](11-live-ops.md) | Bekliyor |

## Uygulama notları — karara bağlandı

[Claude kararları K1–K19](../../design/OVERHAUL_DECISIONS.md) (#19) açık mimari
maddelerin yerini alır. [Schema 3 Yemin/ustalık katalog kaynağı](../../design/emblem/catalog-v2.json)
başlangıç değerlerini taşır; motor henüz bu veriyi tüketmez.

- K1: rezervasyon yok; PR açılırken sıradaki boş migration numarası. Main'deki dosyalar değişmez.
- K2: tarihsel biyolog bonusu uzlaştırılmaz; canlı öncesi sıfır kurulum kararı kaydedildi.
- K3: mühür HUD/VFX için tipli GC paketleri; eski Arts chat kanalı motor fazında kaldırılır.
- K4: Zanaat Rotası atfı §1 satır 5 + sıra 7 + §8 olarak düzeltildi.
- K5 iptal → K9 Yeminler; K10 Hatıralar, K11 roller, K12 Hüner Damgaları. K6 +2/tavan 50 korunur; K7 K13 ile güncellenir.
- K8: rakip yorumları hipotezdir; güncel hook sembolleri doğrulanır; çağıranları silinmeden olay handler'ları kaldırılmaz.
- PR #18 Claude tarafından onaylanıp merge edildi; canlı elle testleri ayrıca açık kalır.
- #15, #16 ve #17 merge edildi. #4–#10 eski UI zinciri hâlâ kendi sıra kuralıyla izlenir.
- Ücretli servis/asset/ayar kullanılmaz. Katalog sayıları simülasyonla doğrulanmadan dengeli kabul edilmez.

## Issue #21 — bağımsız doküman ve veri teslimi
K9–K19 doküman/veri PR'ı Temizlik-2 ile paralel ilerleyebilir; uygulama sırası ve
runtime bağımlılıkları değişmez. Zindan K17 kısa süre hedefleriyle; K19'un son
yorumu dört katmanlı kişisel efekt planıyla uygulanır. Hiçbir canlı kabul tamamlanmadı.
VFX temel isabet/sayı/bütçe dilimi motor öncesi olabilir; ekol/damga katmanları
ilgili motor/paket teslimini bekler. Ücretli içerik izni verilmedi.
#4–#10 zinciri main'e taşınıp kullanıcı tarafından merge edildi; bu runtime fazların tamamlandığı anlamına gelmez.
