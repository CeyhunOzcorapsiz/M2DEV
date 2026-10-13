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
- **Bağlanma (K21):** Yemin ve Yoldaş mührü ilk takıldığında karaktere bağlanır (`socket1`). Ekol mühürü beslemede bağlanacak (3. dilim).
  - Bağlı mühür `GetAntiFlag()` üzerinden GIVE/MYSHOP/SAFEBOX/DROP korumalı görünür. Bu yüzden ticaret, pazar, depo ve yere atma kontrollerine kendiliğinden takılır.
  - Hesap Deposu bu durumu açıkça ayrıca kontrol eder.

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
| MSVC game/db, flag açık ve kapalı | PR'da |
| MSVC istemci ve DumpProto | PR'da |
| CI | PR'da |

## Açık canlı testler

- [ ] Her sınıfta 6 Ekol (1 çekirdek) + 3 Yemin (1 Ağır) + Yoldaş tak; relog, kanal değiştir.
- [ ] Yanlış sınıf, ikinci çekirdek, ikinci Ağır Yemin, aynı mühür, Hatıra yuvası reddedilmeli.
- [ ] Takas ve dolu kasa; savaş içinde değiştirme reddi.
- [ ] Bağlı yemin ticaret, pazar, depo, yere atma ve Hesap Deposu'nda reddedilmeli.
- [ ] Mühür takılıyken karakter statları değişmemeli (ModifyPoints yok).
