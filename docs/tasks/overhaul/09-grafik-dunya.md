# Revizyon 09 — Grafik ve dünya

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 08 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

Karar kaynağı: [K9–K19](../../design/OVERHAUL_DECISIONS.md), Issue #21; eski çelişen kurallar iptal.

## Kapsam

GFX-03 → 01 → 04 → 02 → 05; merkez şehir, kooperatif olaylar ve kamera; mevcut lisanslı asset dönüşümü.

## Uygulama dilimleri

1. `ENABLE_COMBAT_VFX` (K19): veri güdümlü 4 katmanlı isabet efekti (alt sınıf, ekol, damga, kritik) ve bütçe. [Teslim](../../reference/COMBAT_VFX.md).
2. Hit-stop, kamera sarsıntısı ve hasar sayısı birleştirme (K16 kısaltma); diğer oyuncular için yayın ve Tam/Sade/Kapalı.
3. GFX-03 performans, GFX-01 post-process, GFX-04 okunabilirlik, GFX-02 atmosfer, DÜNYA-01..03.

## Kabul kriterleri

- [ ] Aynı sahne/donanımda önce/sonra FPS, frametime ve bellek kanıtı.
- [ ] Telegraph efekt bütçesi tarafından kapatılmaz; UI post-process dışında.
- [ ] 1000 oyuncu/60 FPS hedeftir, ölçülmeden başarı sayılmaz; asset kaynak/lisans listesi.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

- [ ] K19 son yorum: 8 alt sınıf Temel + 16 ekol İmza + 4 aile Damga + Durum; tablo ile seçilir, sabit asset adı yok.
- [ ] ENABLE_COMBAT_VFX açık/kapalı; mevcut hasar paketi; uzak build metadata motor PR'ı bağımlılığı.
- [ ] 80–120 ms parlama, 6–14 kıvılcım/250–400 ms; üç damga toplam isabet tavanını aşmaz.
- [ ] Kendi animasyonu 40–60 ms hit-stop; kamera kapatma/şiddet; sunucu/input/combat saati etkilenmez.
- [ ] K16 sayıları/100 ms hedef başı birleştirme, kritik pop/ekol rengi, tam sayı/boyut/sadece kritik/gizle.
- [ ] Telegraph > kendi > parti > diğer; telegraph kapatılamaz, kalabalık diğerleri Temel katman; Tam/Sade/Kapalı.
- [ ] Ekol başına 3 ücretsiz kozmetik stil, arşiv/önizleme; yalnız renk/doku değişir, şekil/boyut/zaman/güç aynı.
- [ ] Ekran parçacık tavanı ölçülerek belirlenir; rakip dosyası yok, .mse/.mde/doku kaynak-lisans tablosu.

## Elle test

- [ ] Yoğun şehir/boss sahnesi, düşük/yüksek profil, eski görünüm kapalı profil.
- [ ] Device reset/harita değişimi, boss işaretleri, kamera ve düşük VRAM.

- [ ] 8 alt sınıf × 2 ekol yan yana görüntü/video; damga aileleri ve üç damga birleşimi; stil karşılaştırması.
- [ ] Kalabalık/boss sahnesi okunabilirlik ve FPS/frametime tablosu; telegraph her modda görünür; hit-stop sunucu zamanını değiştirmez.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 9 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
