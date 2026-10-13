# Mühür Kasası — Revizyon 04, 2. dilim (yuvalar ve kasa)

Karar kaynağı: [K20 #36](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/36), [K21 #37](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/37). Ön koşul: #38 (Mühür Tozu ve DS dönüşümü).

## Mühür item'ları (`ITEM_EMBLEM`, tip 35)

- **Üretim:** `tools/emblem/generate_seal_items.py` katalogdan 111 item üretir (idempotent).
- **Ekol mühürleri:** 96 adet, `205000 + ekol×10 + rol`. Rol 0 çekirdek, 1–5 destek (Odak, Akış, Ufuk, İvme, Siper).
  - `v0` = ekol, `v1` = 1 (çekirdek) / 2 (destek), `v2` = sınıf, `v3` = alt sınıf.
- **Yeminler:** 11 adet, `205200 + i`; 3'ü Ağır (`v1` = 1).
- **Yoldaş rolleri:** 4 adet, `205300 + i`.
- **Hatıralar** (K10) hesap koleksiyonudur, item değildir; kendi sisteminde gelecek.
- **Ticaret (K21):** Hepsi satılabilir (antiflag yok), tek hücre. İkonlar mevcut DS ikonlarından seçilir: sınıf rengi; çekirdek parlak, destek orta ton.
- **Türkçe isimler:** Rakip oyunlardan alınmadı (VISION, K9–K21).

## Yuvalar ve kasa

- **14 yuva:** Eski DS deste ekipman bölgesinde, `EQUIPMENT` penceresinde `WEAR_MAX_NUM + 0..13` göreli pozisyonlarında.
  - 0–5: Ekol
  - 6–8: Yemin
  - 9–12: Hatıra (şimdilik kilitli)
  - 13: Yoldaş
- **Kasa:** `DRAGON_SOUL_INVENTORY` penceresi (960 hücre). Yeni pencere tipi yok, DB enum'u değişmedi.
- **Takma ve çıkarma** yalnız tipli paketle (`CG 0x0360`, 12 B / `GC 0x0361`, 11 B) yapılır.
- **Doğrulama:** Sunucu, değişiklikten sonraki **tam 14'lü seti** `SealVault::Check` ile denetler:
  - yuva kategorisi
  - sınıf ve alt sınıf
  - tek çekirdek
  - tek Ağır Yemin
  - aynı mühürün iki kez takılmaması
  - Hatıra kilidi
- **Takas:** Önceki mühür, yenisinin boşalttığı kasa hücresine döner; hiçbir şey yere düşmez.
- **Değiştirme kısıtları:** Savaştan sonra 5 saniye geçmeden değiştirilemez. Ticaret, depo, pazar, dükkân, quest veya bekleyen aktarım varken de değiştirilemez.
- **MoveItem:** Mühür yuvalarına giriş ve çıkış genel `MoveItem` ile yapılamaz.
  - Kasa ↔ çanta ve kasa içi taşımalarda kaynak hücre "kendi yeri" istisnası olarak **kullanılmaz** (iki pencerenin hücre numaraları bağımsızdır).
- **Düşen mühür:** Önce kasaya gider. Kasa doluysa çantaya, çanta da doluysa Posta Kutusu'na gider.
- **Bağlanma (K21):** Yemin ve Yoldaş mührü ilk takıldığında karaktere bağlanır (`socket1`). Ekol mühürü ilk beslemede bağlanır (3. dilim).
  - Bağlı mühür `GetAntiFlag()` üzerinden GIVE/MYSHOP/SAFEBOX/DROP korumalı görünür. Bu yüzden ticaret, pazar, depo ve yere atma kontrollerine kendiliğinden takılır.
  - Hesap Deposu bu durumu açıkça ayrıca kontrol eder.

## Besleme, Arındırma, Kilit (3. dilim)

Paket: CG `0x0362` `CraftRequest` (12 B: sequence, action, cell, slot). `slot=255` kasa hücresini, `0..13` takılı yuvayı hedefler. Cevap, aynı GC `0x0361` paketinde `action = 10 + işlem` ile gelir. Durum kodları: `MaxLevel`, `NoDust`, `NoYang`, `Locked`.

Mühür soketleri: `socket0` besleme seviyesi (0..5), `socket1` bağlı, `socket2` kilitli.

| Besleme | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|
| Mühür Tozu (59000) | 10 | 25 | 50 | 100 | 200 |
| Yang | 50.000 | 150.000 | 400.000 | 1.000.000 | 2.500.000 |

- **Besleme deterministiktir (K14):** başarısızlık, kırılma veya seviye kaybı yoktur.
  - Sunucu önce toz ve yang yeterliliğini kontrol eder, sonra ikisini düşer, en son seviyeyi yazar.
  - Toz çantadan alınır. Malzeme Deposu'ndaki toz önce çantaya çekilir; doğrudan depodan tüketim Revizyon 07 Zanaat'ta gelecek.
  - Ekol mühürü ilk beslemede bağlanır (K21). Yemin ve Yoldaş zaten takılınca bağlanır.
  - Takılı mühür de beslenebilir.
- **Arındırma** yalnız kasadaki, kilitsiz mühürde yapılır; takılı mühür asla yok edilmez.
  - Taban toz: Ekol çekirdeği 40, Ekol desteği 20, Ağır Yemin 60, Yemin 30, Yoldaş 25.
  - Besleme için harcanan tozun yarısı (tam sayı) da geri gelir. Bağlı mühür bunun yarısını verir (K21).
  - Arındırma, beslemeye harcanandan fazla toz geri vermez; döngüyle toz üretilemez (birim testi).
  - Toz çantaya, çanta doluysa Posta Kutusu'na gider.
- **Kilit** yalnız sahibin kendi korumasıdır. Kilitli mühür arındırılamaz, NPC'ye satılamaz ve yere atılamaz (`GetAntiFlag` SELL|DROP ekler).
- Her işlem `ItemLog`'a yazılır (`SEAL_FEED`, `SEAL_SALVAGE`).
- Savaş, ölüm, ticaret, depo, dükkân, quest ve bekleyen aktarım sırasında reddedilir (`Busy`).
- Arayüz: **Besle (+1)**, **Arındır**, **Kilitle/Kilidi Aç** düğmeleri. Tooltip; besleme seviyesini, bağlılığı, kilidi ve arındırma getirisini gösterir. Maliyeti istemci yalnız gösterir; sunucu yeniden hesaplar.

## Dizilimler (4. dilim)

Paket: CG `0x0363` `LoadoutRequest` (10 B: sequence, action, index). Cevap GC `0x0361`'de `action = 20 + işlem` ile gelir; `slot` alanı `index | (eksik << 4)` taşır.

- 3 dizilim vardır. **Kaydet**, takılı 14 mühürün **item ID**'lerini sunucuda saklar (quest flag `seal_loadout.<n>_<yuva>`); kopya veya vnum saklanmaz. Relog ve kanal değişiminde korunur.
- **Uygula** şu sırayla çalışır:
  1. Her ID, bu karakterin kasasında ya da takılı yuvasında duran, ticarette olmayan bir mühüre çözülür. Satılan, arındırılan veya artık sahip olunmayan mühürler sayılır ve o yuva boş bırakılır. Aynı ID iki kez geçerse eksik sayılır.
  2. Hedef set `Check` ile **tam olarak** doğrulanır (sınıf, tek çekirdek, tek Ağır Yemin, kopya). Hata varsa hiçbir şey değişmez.
  3. Dizilimde olmayan takılı mühürler için kasada yer olup olmadığı önceden hesaplanır. Yer yoksa `Full` döner, hiçbir şey değişmez.
  4. Bütün taşımalar tek çağrıda yapılır. Takılamayan mühür `AutoGiveItem` ile önce kasaya, sonra çantaya, sonra Posta Kutusu'na döner. Yemin ve Yoldaş takılınca bağlanır (K21).
- Savaştan sonraki 5 sn içinde, ticaret, depo, dükkân, quest ve bekleyen aktarım sırasında uygulanamaz.
- Dizilim adları istemcide yerel tutulur (`config/seal_loadouts.json`, karakter adına göre, en fazla 24 karakter). Ad yalnız görünümdür; sunucu yalnız indeks bilir.

## Stat güvenliği

- Mühürler takıldığında `ModifyPoints` çağrılmaz. Roll satırları normal stat olarak **uygulanmaz**; etkiler mühür motorundan gelir (Revizyon 05). Çıkarırken de stat düşürülmez.
- DS aktivasyon ve deaktivasyonu artık yalnız gerçek DS item'larına çalışır. Mühürler eski deste hücrelerinde dursa da DS bonusu almaz.

## Simyanın kapatılması (flag açıkken)

- DS yeterliliği verilmez, deste aktive edilemez, DS rafine penceresi açılmaz.
- İstemcide DS düğmesi Mühür Kasası'nı açar.

## Flag

- `ENABLE_SEAL_VAULT` sunucuda ve istemcide varsayılan **OFF**.
- `ITEM_EMBLEM` tipi ve item satırları flag'den bağımsız olarak yüklenir. Flag kapalıyken mühürler normal item gibi durur, takılamaz.

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/seal_vault`: kurallar (kategori, sınıf, çekirdek, Ağır Yemin, kopya, Hatıra kilidi, paket) | ✅ |
| `tools/tests/seal_vault`: katalog satır sözleşmesi | ✅ |
| `tools/tests/seal_vault`: craft paketi, arındırma tablosu, kırpma, toz döngüsü yok | ✅ |
| `tools/tests/seal_vault`: dizilim paketi ve cevap kodlaması | ✅ |
| MSVC game/db, flag açık ve kapalı | PR'da |
| MSVC istemci ve DumpProto | PR'da |
| CI | PR'da |

## Açık canlı testler

- [ ] Her sınıfta 6 Ekol (1 çekirdek) + 3 Yemin (1 Ağır) + Yoldaş tak; relog, kanal değiştir.
- [ ] Yanlış sınıf, ikinci çekirdek, ikinci Ağır Yemin, aynı mühür, Hatıra yuvası reddedilmeli.
- [ ] Takas ve dolu kasa; savaş içinde değiştirme reddi.
- [ ] Bağlı yemin ticaret, pazar, depo, yere atma ve Hesap Deposu'nda reddedilmeli.
- [ ] Mühür takılıyken karakter statları değişmemeli (ModifyPoints yok).
- [ ] +0→+5 besle; her adımda toz ve yang tam düşmeli, seviye relog ve kanal değişiminden sonra korunmalı.
- [ ] Eksik toz veya yang ile besleme reddedilmeli, hiçbir şey düşmemeli.
- [ ] Beslenen Ekol mühürü bağlanmalı; ticaret ve pazarda reddedilmeli.
- [ ] Kilitli mühür arındırılamamalı, NPC'ye satılamamalı; kilit açılınca arındırılabilmeli.
- [ ] Takılı mühür arındırılamamalı. Dolu çantada arındırma tozu Posta Kutusu'na gelmeli.
- [ ] 3 dizilim kaydet; aralarında geçiş yap. Relog ve kanal değişiminden sonra dizilimler korunmalı.
- [ ] Dizilimdeki bir mühürü arındır veya ticaretle ver; uygulamada o yuva boş kalmalı ve eksik sayısı gösterilmeli.
- [ ] Kasa doluyken uygulama `Full` ile reddedilmeli; hiçbir mühür yer değiştirmemeli.
- [ ] Alt sınıf değişince eski dizilim `WrongClass` ile reddedilmeli.
