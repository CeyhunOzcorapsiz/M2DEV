# Rota Sözleşmeleri (Revizyon 08, 1. dilim)

Flag: `ENABLE_CONTRACTS`, sunucuda ve istemcide varsayılan **OFF**. Sunucuda `ENABLE_SEAL_VAULT` gerektirir; ödüllerden biri mühürdür ve paketler aynı bloktadır.

Nihor'daki Kehanet panelinin (Lapis ile kör çekiliş, Auto ve "Gamba") yerine geçer (plan §4.6). Kör çekiliş ve otomatik çekiliş yoktur.

## Kurallar

- **Aileler:** Av, Zanaat, Gelişim, Ganimet, Demircilik, Zindan. Her ailede 2 teklif vardır: Kolay ve Zor.
- **Teklif sabittir:** Karakter + UTC günü + aile + yuvanın saf bir fonksiyonudur (`Contract::MakeOffer`).
  - Relog, kanal değişimi veya pencereyi kapatıp açmak teklifi **değiştirmez**. Ertesi gün yenisi gelir.
  - Hedef sayısı tabanın %90–110'u arasında deterministik olarak değişir.
- **Teklif önce gösterilir:** hedef, süre (3 saat) ve ödül.
- Aynı anda tek aktif sözleşme olur. Her teklif günde bir kez alınabilir (bırakılsa bile).
- **İlerleme sunucuda sayılır.** Partide, aynı haritada 50 m içindeki üyeler kesimleri paylaşır.
- Süre dolunca sayaç durur. Bitmiş bir sözleşmenin ödülü süre dolduktan sonra da alınabilir.

| Aile | Kolay | Zor |
|---|---|---|
| Av | ~150 canavar (seviyen −15 ve üstü) → 60 Mühür Tozu | ~8 metin → Damga Taslağı: Güç |
| Zanaat | ~3 mühür besle/arındır → Damga Taslağı: Ritim | ~6 → Hüner Mürekkebi |
| Gelişim | ~200 canavar (seviyen ±5) → 80 Mühür Tozu | ~400 → Damga Taslağı: Alan |
| Ganimet | ~20 malzeme topla → 50 Mühür Tozu | ~40 → Damga Taslağı: Odak |
| Demircilik | ~3 yükseltme denemesi → 100 Mühür Tozu | ~6 → Hüner Mürekkebi |
| Zindan | ~2 boss → **kendi alt sınıfından, adı teklifte yazan** bir destek mührü (beceri grubu yoksa 120 toz) | ~4 boss → 2 Damga Taslağı: Odak |

**Ekonomi:** Ödüller yang değil, mal ve tozdur; yani yang kaynağı (faucet) eklenmez. Ödüller K21 ticaret matrisine uyar: taslak ve toz serbest, mühür beslenince bağlanır.

## Akış ve güvenlik

- **Paket:** CG `0x0390` Request (11 B). GC `0x0391` Info (26 B).
  - Aksiyonlar: List, Accept, Claim, Abandon.
  - Aktif sözleşme `slot = 0xFF` ile gönderilir.
- **Durum:** Quest flag'lerde tutulur (`contract.*`). Karakter kaydıyla birlikte gider; relog ve kanal değişimi korunur.
  - Kabulde aktif sözleşme en son yazılır.
  - Ödül alınırken önce sözleşme temizlenir, sonra ödül verilir. Aynı tick'teki ikinci Claim aktif sözleşme bulamaz.
  - Sequence koruması var; tekrar paket iki kez işlenmez.
- Ödül çantaya, çanta doluysa Posta Kutusu'na gider.
- **Log:** `CharLog` `CONTRACT_ACCEPT`, `CONTRACT_CLAIM`, `CONTRACT_ABANDON`.
- **İstemci:** **K** tuşu pencereyi açar.

## Henüz yok

- K17 kısa zindan akışı (aşama HUD'u, 1,5 sn geçiş, Tekrar gir, bilet), zorluk kademeleri, mutatörler, saatlik verim bütçesi.
- K15 Direnç Eşiği, Kadim Geçitler, Lonca Baskını, dünya olayları.
- Saat Yemini için aşama zamanlayıcısı (motor tarafı hazır, bekliyor).

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/contracts`: deterministik teklif (yeniden çekiliş yok), günlük değişim, kendi alt sınıf mührü, sınırlar, paket | ✅ |
| MSVC game: tüm flag'ler açık ve kapalı | ✅ |

## Açık canlı testler

- [ ] Teklifi gör, relog yap: teklif aynı kalmalı. Ertesi gün değişmeli.
- [ ] Kabul et, ilerlet, relog ve kanal değiştir: ilerleme korunmalı. Ödülü al: tek kez gelmeli, çanta doluysa postaya.
- [ ] Partide kesim paylaşımı, mesafe ve harita sınırı.
- [ ] Bırakılan teklif aynı gün tekrar alınamamalı.
