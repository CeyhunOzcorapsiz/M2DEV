# Hüner Damgaları (Revizyon 06)

Flag: `ENABLE_SKILL_MARKS`, sunucuda ve istemcide varsayılan **OFF**. Etkiler mühür motoru üzerinden uygulandığı için `ENABLE_EMBLEM_V2` gerektirir; damgaların çalışması için mühür takmak gerekmez.

Kararlar: K12 (deterministik beceri ağacı) ve K21 (taslaklar ticari maldır, basınca tükenir).

## Kurallar

- **Hangi beceriler:** Yalnız saldırı becerileri (`SKILL_FLAG_ATTACK`). Karakterin kendi sınıfına ait ve seviyesi olan beceriler.
- **Yapı:** Her beceride 3 kademe var; her kademede 2 seçenekten biri seçilir.
  - Rastgele pasif, roll veya üretim yoktur.
  - Aynı seçenek iki kez seçilemez (`Same`).
- **Kademe kilitleri:** 20 (M1), 30 (G1) ve 40 (P) beceri seviyesi.
  - K12, kilitleri Yıldız Haritası'nın mitik düğümlerine bağlıyor; o düğümler yazılınca bu eşikler onlara taşınır.

| Kademe | A | B |
|---|---|---|
| 1 | **Keskin Damga** (Güç): becerinin hasarı +%8 | **Tasarruf** (Ritim): SP −%15. Desteklerle birlikte toplam en fazla %50. |
| 2 | **Kısa Nefes** (Ritim): bekleme süresi −%10. Taban 1 sn; desteklerle toplam en fazla %40. | **Çoklu Damga** (Alan): becerinin hedef sınırı +1; ekol etkilerinde de +1 hedef. |
| 3 | **Kan Bedeli** (Güç): SP yerine HP harcar, hasar +%12. Cast seni %20 max HP'nin altına indiremez. | **Ekol Damgası** (Odak): becerinin ekolü çekirdekse ana kaynak sınırı +1. Ejderha Nefesi'nin yanık tavanı yine 5'tir. |

Tüm etkiler hesaplanmış tamsayılara uygulanır. Paylaşılan `CSkillProto` değişmez.

## Bedel (K21)

| İşlem | Bedel |
|---|---|
| Boş kademeye damga basmak | Seçeneğin ailesinden 1 **Damga Taslağı** + 100.000 / 250.000 / 500.000 yang |
| Damgayı değiştirmek | Yeni ailenin taslağı + 1 **Hüner Mürekkebi** + 500.000 / 1.000.000 / 2.000.000 yang. Eski taslağın tam yarısı (20 Mühür Tozu) **kesin olarak** geri döner; çanta doluysa Posta Kutusu'na gider. |

**Item'lar:**

| Vnum | Item |
|---|---|
| 205500 | Damga Taslağı: Güç |
| 205501 | Damga Taslağı: Ritim |
| 205502 | Damga Taslağı: Alan |
| 205503 | Damga Taslağı: Odak |
| 205510 | Hüner Mürekkebi |

- Hepsi yığılabilir `ITEM_MATERIAL`'dır. Ticaret, pazar ve depoya serbestçe girer.
- NPC'ye satış fiyatı 0'dır, yani yang kaynağı (faucet) değildir.
- `tools/emblem/generate_seal_items.py` ile üretilir; istemci `item_proto` DumpProto ile yeniden oluşturuldu.

## Akış ve güvenlik

- **Paket:** CG `0x0380` Request (11 B: sequence, skill, stage, choice). GC `0x0381` Info (11 B: sequence, status, skill, choices).
  - `choices` her kademe için 2 bit tutar (0 boş, 1 A, 2 B).
  - Login'de her damgalı beceri için bir Info gönderilir (sequence 0).
- **Sıra:**
  1. Sequence kontrol edilir; tekrarlanan paket asla iki kez ücretlenmez.
  2. Meşgul durumlar kontrol edilir: ölüm, ticaret, depo, dükkân, quest, bekleyen aktarım.
  3. Beceri ve kademe kilidi kontrol edilir.
  4. Taslak, mürekkep ve yang yeterliliği kontrol edilir.
  5. Bedeller düşülür.
  6. Damga belleğe ve DB'ye yazılır.
  - Bedel ve yazma aynı sunucu tick'inde olur.
- **DB:** Tablo `player.player_skill_mark` (014).
  - Birincil anahtar `(player_id, skill_vnum)`.
  - CHECK kısıtı geçersiz kademe değerlerini reddeder.
  - Yazma tek satırlık, idempotent bir `INSERT … ON DUPLICATE KEY UPDATE` sorgusudur ve async gider (ana thread'i bloklamaz).
  - Login'deki yükleme de async'tir (`FuncQuery`). Yükleme bitmeden gelen istek `NotLoaded` ile reddedilir.
  - Geçersiz satırlar `syserr`'e yazılır ve atlanır.
- **Bilinen sınır:** Yazma async olduğu için kanal değişiminin ilk milisaniyelerinde bir yarış penceresi var. Damgayı basıp hemen kanal değiştiren oyuncu yeni kanalda eski damgayı görebilir. Kayıt kaybolmaz; bir sonraki girişte doğrusu yüklenir.
- **Log:** `CharLog` `SKILL_MARK` (beceri, kademe, eski ve yeni seçim, ödenen yang).

## İstemci

- Mühür motoru açıkken **Y** tuşu Hüner Damgaları penceresini, **U** tuşu Mühür Kasası'nı açar. Bu tuşlar eskiden prototip pencereleri açıyordu.
- Pencerede beceriler ve kademeler listelenir. Seçilen damga işaretli görünür; kilitli kademe pasif kalır. Bedel ve açıklama gösterilir.

## Henüz yok

- K19 damga aileleri için görsel katmanlar: Revizyon 09.
- Yıldız Haritası mitik düğümleri.

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/emblem_engine/marks_tests.cpp`: 2 bit paketleme, şema paritesi, aileler, bedeller, paket | ✅ |
| `tools/ci/check_skill_marks.py` (014, MariaDB 13 izole): idempotent upsert, üzerine yazma, CHECK kısıtları | ✅ |
| Tam migration zinciri (`check_migrations.py`) | ✅ |
| `tools/tests/seal_vault/catalog_tests.py`: 4 taslak + mürekkep satırı | ✅ |

## Açık canlı testler

- [ ] Her kademede bas ve değiştir; taslak, mürekkep, yang ve toz iadesi tam olmalı. Relog ve kanal değişiminden sonra damga korunmalı.
- [ ] Eksik taslak, mürekkep veya yang durumunda hiçbir şey düşmemeli. Kilitli kademe reddedilmeli.
- [ ] Aynı paketi tekrar gönder: tek kez ücretlenmeli.
- [ ] Kan Bedeli: SP sıfırken cast edilebilmeli; %20 HP'nin altına inmemeli.
- [ ] Çoklu Damga: hedef sayısı +1. Kısa Nefes ve Tasarruf: süre ve SP düşmeli.

## Ustalık Yazıtı (K6, 2. dilim)

Flag: `ENABLE_MASTERY_INSCRIPTION`, sunucuda varsayılan **OFF**.

- **Item:** 205520 **Ustalık Yazıtı** (`ITEM_USE`, yığılabilir, ticari; Kahraman zindanı kaynağı içerikle bağlanacak).
- **Kullanım:** Alt sınıf başına bir kez basılır (quest flag `mastery.inscription_<sınıf>_<grup>`). Alt sınıfın bütün becerileri **+2 etkin seviye** güçte vurur. Roll yoktur.
- **Etkin seviye:** `min(50, kayıtlı seviye + 2)` (K6: diğer bonuslarla birlikte tek kez, tavan 50).
  - Kayıtlı beceri seviyeleri 40'ı aşmaz. Veritabanı, beceri kitabı akışı ve istemci beceri penceresi değişmez.
  - Öğrenilmemiş beceri (seviye 0) güç kazanmaz.
- **40'ın üstündeki güç:** Sınıf tablosunun son adımı (39→40 farkı) aynı adımla sürdürülür. Güç düşmez ve sıçramaz.
- `common/mastery_inscription.h`, `tools/tests/emblem_engine/mastery_tests.cpp`.
- **Açık canlı test:** Yazıtı bas; aynı becerinin hasarı ve süresi artmalı; ikinci yazıt reddedilmeli; diğer alt sınıfta etkisiz olmalı.
