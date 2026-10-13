# Mühür Tozu ve Simya→Toz dönüşümü — Revizyon 04, ilk dilim

Karar kaynağı: [K20, #36](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/36). Taban: Revizyon 03 (#29–#35) sonrası main.

## Ne değişti

- **Mühür Tozu (`59000`):** Yeni malzeme. ITEM_MATERIAL, tek hücre, yığınlanır; antiflag ve süre yok. Malzeme Deposu'na girebilir. İkonu mevcut bir asset'ten (`31077`) alınır. TR/EN adı ve açıklaması eklendi. İstemcinin `item_proto` dosyası DumpProto ile yeniden üretildi (aynı araç, değiştirilmemiş veriden repodaki dosyanın bayt bayt aynısını üretiyor).
- **Migration `013_dragon_soul_to_seal_dust.sql`:** Eski Ejderha Taşı (DS) item'larını Mühür Tozu'na çevirir.
  - **Kapsam:** vnum'un ilk iki hanesi 11–16 olan bütün item satırları (DS envanteri, takılı desteler, depo/mall). DS item'ları GIVE/SAFEBOX antiflag'li olduğu için normalde yalnız ilk ikisinde bulunur.
  - **Miktar:** `taban[derece] × (adım+1) × (4+güç) DIV 4 × adet`. Taban değerleri 1/3/8/20/50; derece 4'te, adım 4'te, güç 6'da sınırlanır.
  - **Teslim:** Toz, sahibin hesabındaki **Malzeme Deposu** bakiyesine yatar (hesap geneli, çantada yer gerektirmez). SAFEBOX/MALL satırlarının sahibi hesaptır, diğer pencerelerde karakterdir.
  - **Tek telafi:** `ds_conversion_log` (PK `item_id`) aynı item'ın ikinci kez çevrilmesini engeller; migration'ı tekrar çalıştırmak ya da relog toz çoğaltmaz.
  - **Arşiv:** Orijinal satır bütün kolonlarıyla `retired_ds_item` tablosuna taşınır. Bu ID'ler item ID yüksek su seviyesine dahildir ve tekrar verilmez.
  - **Atomiklik:** Ledger, arşiv, bakiye ve silme tek transaction'da yapılır; her adım `ROW_COUNT` ile doğrulanır. uint32 bakiye sınırı aşılırsa (CHECK) dönüşümün tamamı geri alınır.
  - **Atlananlar:** Sahibi çözülemeyen satırlar (silinmiş karakter) atlanır ve elle denetime bırakılır.

## Dağıtım

1. Bütün game, auth ve db süreçleri kapalıyken yedek alınır, ardından 013 uygulanır. Migration sonunda `CALL m2dev_convert_dragon_souls()` çalışır.
2. Bakım sırasında yeni DS item'ı oluşursa prosedür tekrar çağrılabilir (idempotent).
3. Yeni db binary'si (ID yüksek su seviyesi) ile istemci `item_proto`, `item_list` ve `itemdesc` dosyaları birlikte dağıtılır.

Bu dilim DS penceresini ya da DS kutularını henüz kapatmaz. Bunlar 2. dilimde (`ITEM_EMBLEM` + 14 yuva + Kasa penceresi) aynı flag ile yapılacak.

## Doğrulama

`tools/ci/check_ds_dust.py` şunları doğrular:
- formül ve sınırlar
- hesap bakiyesine yatırma
- tam arşiv (socket ve bonuslar dahil)
- idempotent ikinci çalıştırma
- DS olmayan item ve sahipsiz satırın dokunulmadan kalması
- taşma durumunda tam geri alma

Yerel MariaDB 13 (snapshot isolation ON) üzerinde 001→013 zinciri geçti.

## Açık canlı testler

- [ ] Gerçek veri kopyasında: DS item sayısı = ledger satırı = arşiv satırı. Hesap bazında toz = ledger toplamı.
- [ ] Toz Malzeme Deposu'ndan çekilip relog yapılır; bakiye ve item tutarlı kalmalı.
