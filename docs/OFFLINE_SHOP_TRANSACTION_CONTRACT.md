# Offline shop mutasyon geçişi — önkoşullar ve kayıt sözleşmesi

7 Ekim kaynak incelemesi. Bu belge aktif transaction uygulaması değildir.
Bilgi/arama akışları async oldu; purchase/deposit/withdraw/close ayrı iş olarak açık.

## Doğrulanan mevcut durum

- `m2dev-server/sql/player.sql`: `player` Aria, `item` InnoDB. Migration 003'te
  iki offline-shop tablosu InnoDB. Bunlar depo kaynaklarıdır; gerçek kurulum
  engine'leri ayrıca `information_schema.tables` üzerinden doğrulanmalıdır.
- `BuyItem`: ilan koşullu DELETE, game Yang düşümü ve seller-credit UPDATE ayrı
  adımlardır. Credit hata verince yalnız log yazılır. Commit/cevap kopmasında
  yeniden işleme ve oyuncu item/Yang sonucu için kalıcı işlem kaydı yoktur.
- `OpenShop`: ilan satırı kopyalanır, sonra asıl item kaldırılır. İlan şemasında
  asıl item ID'si yoktur; yalnız vnum/adet/socket ve yedi attr kopyası vardır.
- `CPlayerTableCache::OnFlush` bütün oyuncu snapshot'ını `CreatePlayerSaveQuery`
  üzerinden yazar. `CItemCache::OnFlush` ID bazlı save/delete kuyruğuna gider.
  Yeni DB transaction sonucu eski cache/save ile ezilmemelidir.

## V2 için gerekli garanti

Bir purchase'ın oyuncu Yang düşümü, ilanı claim etmesi, satıcı kasa artışı ve
alıcıya ait kalıcı teslim kaydı **tek DB commit** ile sonuçlanmalıdır. Tüm
etkilenen satırlar tam beklenen sayıda olmalıdır. Bir adım başarısızsa rollback;
game başarı cevabı veya item verme yoktur. Game'de `AutoGiveItem` tek başına
kalıcılık/teslim kanıtı değildir.

İşlem anahtarı oyuncu + kalıcı 64-bit operation ID olur. Aynı anahtar aynı
parametrelerle aynı sonucu döndürür; farklı ilan/maliyetle yeniden kullanımı
reddedilir. DB cevabı kaybolduysa timeout, işlemin başarısız olduğu anlamına
gelmez: aynı anahtarın sonucu sorulur. Commit sonrası sonuç tekrar okunabilmeli;
işlem kaydı ve teslim kaydı restart boyunca korunmalıdır.

| Nokta | Kalıcı sonuç | Yeniden bağlanma davranışı |
|---|---|---|
| Commit öncesi kopma | Rollback veya henüz sonuçlanmamış işlem | Aynı operation ID ile durum sor |
| Başarısız commit | Yang/ilan/kasa değişmez, teslim yok | Belgelenmiş ret sonucu göster |
| Commit sonrası cevap kopması | Yang düşmüş, ilan tek kazananlı, kasa/teslim kayıtlı | Sonucu ve mevcut item'i yükle; ikinci item üretme |
| Game item yerleştirme/relog | Kalıcı teslim kaydı/item kimliği geçerlidir | Item ID/revision üzerinden aynı teslimi uzlaştır |
| Kasa çekme cevabı kopması | Kasa düşümü + player ödemesi tek commit | Aynı operation ID ikinci ödeme yaratmaz |

## Cache ve inventory koordinasyonu

1. Oyuncu/item oturumunun save sırası ve DB cache'i için fence/revision tasarla.
   Bekleyen para/item hareketlerini sunucuda engelle; disconnect bu garantiyi
   atlamamalı. Eski snapshot commit sonucunu geri yazamamalı.
2. DB mutation worker kendi bağlantısında transaction yürütmeli. ReturnQuery
   kuyruğuna ayrı ayrı START/UPDATE/COMMIT koymak bağlantı ve sıra garantisi değildir.
   Ağır SQL game thread'inde veya DB ana event thread'inde çalıştırılmamalı.
3. Envanter slot rezervasyonu game tarafında; DB kalıcı teslim/ownership sonucu
   game'de tekrar doğrulanır. Beklerken dolan envanter ödülü ground-drop'a çevirmemeli.
4. Eski item DELETE/save kuyruğunun commit sonrası yeni sahipteki item'i silmesini
   engelle. Asıl item kimliği + revision/escrow kaydı zorunlu; yalnız vnum/attr
   eşleştirmesi yeterli değildir. Aynı özellikli iki meşru item bulunabilir.
5. Fiyat, gold/kasa tavanı, sahiplik, antiflag, exchange/lock ve ilan süresi
   sunucuda yeniden doğrulanır. Satın alma/owner-return/expiry tek kazananlıdır.

## Şema ve geçiş kapısı

Player Aria ise doğrudan dört tablo transaction'ına güvenilmez. V2 açılmadan
transaction kapsamındaki tablolar InnoDB ve gerekli unique/index sözleşmesiyle
uyumlu olmalıdır. Engine dönüşümü ve işlem/teslim/revision şeması için yeni
migration gerekir. Mevcut 001–005 değiştirilmez; 006–011 rezervasyonları nedeniyle
yeni migration yazmadan önce master plan, görevler ve numara sözleşmesi birlikte
güncellenmelidir. Bu bilgi dilimi hiçbir migration/engine dönüşümü yapmaz.

Eski ilanlarda asıl item ID'si olmadığı için otomatik sahiplik uzlaştırması
varsayılmaz. Geçiş bakım penceresi, cache boşaltma, audit/yedek ve legacy ilanların
nasıl kapatılacağı migration PR'ında somutlaştırılmalıdır. Canlı DB/veri üzerinde
burada değişiklik yapılmadı.

## Kabul testleri

- İki game core'dan aynı ilan; purchase/close/expiry yarışı; aynı operation ID.
- SQL hata/etkilenen satır 0/2, deadlock ve commit cevabı kaybı.
- Oyuncu/item cache eski snapshot flush'u, game/DB crash ve restart.
- Full inventory, relog/kanal değişimi, başarısız teslim ve tekrar durum sorgusu.
- Gold/kasa sınırı, 3 socket/7 attr kayıpsızlık, olmayan/başkasının item'i.
- Her senaryoda item sayısı ve toplam Yang'ın beklenen tek değişimini karşılaştır.

Bu testler ve v2 mutation kodu henüz çalıştırılmadı. Claude review kullanıcı
isteğiyle ertelenmiştir; fazın bütün mutasyon kriterleri açık kalır.

## 7 Ekim — transaction worker altyapısı

`ENABLE_OFFLINE_SHOP_TRANSACTIONS` CMake seçeneği varsayılan kapalıdır. Açıkken
DB target'ı bağımsız `OfflineShopTransactionWorker` sınıfını derler; üretim
sunucusu henüz worker oluşturmaz veya ona purchase/withdraw isteği göndermez.
Legacy mutasyon akışı devam eder; bu altyapı onun dupe/crash sorununu çözmüş sayılmaz.

Worker kabul edilen her planı kendi thread'inde, yalnız o plana ait yeni MariaDB
bağlantısında çalıştırır. Auto-reconnect ve multi-statements kapalıdır. En fazla
32 DML adımı, adım başına 8192 byte ve sonuçları alınmamış işler dahil 128 iş
kabul edilir. SQL yalnız güvenilir DB builder'larından gelmelidir; oyuncu paketinde
SQL veya credentials taşınmaz. Worker ve bağlantı bilgilerinin loglanması yoktur.

Her adımın etkilenen satır sayısı 64-bit olarak tam beklenen değere eşit olmalıdır.
Hata/uyuşmazlıkta sonraki adımlar çalışmaz, rollback denenir. Başarılı commit ayrı
sonuçtur; başarısız commit veya rollback `Unknown` döner. Otomatik retry/refund
yoktur. Bağlantı her iş sonunda kapatılır; başarısız session sonraki işe taşınmaz.
`Stop` yeni işleri reddeder, kabul edilenleri bitirir; sonuçlar ana thread'de
`Pop` ile alınır. Stop/Pop ve nesne ömrü DB ana thread'i tarafından yönetilmelidir.

Bu mekanizma hedef tabloların InnoDB olduğunu kendiliğinden doğrulamaz; operasyon
kimliği, durable journal, schema gate, cache fence ve sahiplik/antiflag/envanter
kontrolleri sonraki entegrasyonun zorunlu önkoşullarıdır. Worker context ID'si
idempotency garantisi değildir. Şema değişmedi, yeni migration yoktur.

Yerel MSVC Release game+db, transaction flag açık ve kapalı derlemeleri geçti.
Yerel native regresyon 6/6 geçti: mevcut dört test ve transaction flag açık/kapalı.
SQL hata noktaları, 0/2/32-bit üstü satır sayısı, rollback/commit cevabı kaybı,
geçersiz plan ve DDL/multi-statement reddi doğrulandı. Gerçek worker MariaDB testi
hafif migration CI'ında geçti: [CI 37621001989](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37621001989),
kaynak `9bc11519`. Ayrı disposable InnoDB fixture'ında iki alıcıdan yalnız biri
commit etti; Yang toplamı, tek teslim, SQL hata rollback'i, kuyruk sınırı ve
shutdown doğrulandı. Baseline + 5 migration ve mevcut arama/info SQL testleri de geçti.
Bu CI'da worker flag açık Linux game+db derlemesi de geçti. Sonraki teslim
commit'i yalnız doğrulama belgelerini günceller; test edilen kaynak aynıdır.
Canlı oyun/cache/journal/crash/relog garantileri henüz test edilmedi.

## Migration 006 — şema hazırlığı

Plan/görev rezervasyonları güncellendikten sonra 006 eklendi: player/item InnoDB,
economy/ownership/ledger revision'ları, nullable legacy source item kimliği,
operation journal, escrow ve revision başına tek teslim. 001–005 değiştirilmedi.
Önceki bölümlerdeki 006–011 rezervasyon notu bu adımda 007–012 olarak güncellendi.
[Bakım ve etkinleştirme koşulları](OFFLINE_SHOP_V2_SCHEMA_DEPLOYMENT.md) zorunludur.
Şema cache guard'ı aktif etmez; eski REPLACE/koşulsuz save yolları, journal ID/hash
builder/resolver, revision paketleri ve mutation protokolü henüz uygulanmadı.
Yerel migration kopya/ad kontrolü 6/6 geçti. `d2bbaa12` için
[CI 37658225776](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37658225776)
MariaDB'de baseline + 001–006, journal/hash/teslim tekilliği, legacy koruma,
revision guard/rollback ve gerçek worker regresyonlarını geçti.
