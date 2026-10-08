# Offline shop V2 — migration 006 ve etkinleştirme kapısı

Bu adım şemayı hazırlar. Game/DB cache'i, mutation protokolü ve worker business
builder'ları henüz V2'ye bağlanmadı. `ENABLE_OFFLINE_SHOP_TRANSACTIONS` varsayılan
kapalıdır; açık derleme de worker oluşturmaz. Migration uygulamak V2'yi açmaz.

## Sıra ve bakım

FAZ 1, Paragon'dan önce transaction şemasına ihtiyaç duyduğundan 006 bu işe
ayrıldı. Uygulanmış 001–005 değiştirilmedi; Paragon/dokuz efsun/pet/rün/portal/sefer
rezervasyonları 007/008/009/010/011/012 oldu. Güncel canlı uygulama planı portal 011 / sefer 012 sırasını içerik bağımlılığına
göre çözdü; 007–012 henüz uygulanmış şema değildir.

006 normal oyun trafiği altında uygulanmaz. Tüm kanallar/game core'ları ve DB
core durdurulup bekleyen save'ler tamamlanmalı; player DB'sinin geri yüklemesi
doğrulanmış yedeği alınmalıdır. `player` ve `item` InnoDB dönüşümü tablo boyutuna
göre disk alanı/zaman/lock gerektirir. Canlı kurulum kapasitesi burada ölçülmedi.
001–006 bir kez sırayla uygulanır; dosya migration runner yerine geçmez, DDL
adımları bütün olarak transaction içinde rollback edilemez. Yarıda kalırsa
otomatik tekrar çalıştırma yerine tamamlanan adımlar incelenmeli ve bakım içinde
yedekten dönüş veya hedefli onarım yapılmalıdır. 006 için varsayılan "down" yoktur.

Worker açılmadan `information_schema.tables` üzerinden `player`, `item`,
`offline_shop`, `offline_shop_item` ve üç V2 tablonun InnoDB olduğu doğrulanmalıdır.
Şema/engine kontrolü başarısızken V2 fail-closed olmalı; legacy mutasyona otomatik
fallback yapılmamalıdır. Bu runtime gate henüz uygulanmadı.

Migration eski player/item/ilan değerlerini korur ve revision'ları sıfırla başlatır.
Legacy ilanda `source_item_id/source_item_revision` NULL kalır. Attribute/vnum ile
asıl item ID'si tahmin edilmez. V2 açılmadan legacy ilanlar bakımda eski sahip iade
akışıyla kapatılmalı, item/Yang audit'i alınmalı; bu iade işlemi burada yapılmadı.
V2 rollback'i veri oluşmadan bakım yedeğinden dönüşle yapılabilir. V2 işlemlerinden
sonra eski cache/binary'ye dönüş; yeni ledger/teslimlerin uzlaştırılmasını ve güncel
veriyi koruyan ayrı geri dönüş planını gerektirir.

## Kalıcı kayıt sözleşmesi

- `offline_shop_operation`: `(actor_id, operation_id)` tekil sonuç anahtarıdır.
  operation ID server tarafından güvenli/kalıcı olarak ayrılmalı; `context` veya
  process-local sayaç bunu sağlamaz. Ayırma servisi henüz yoktur. Request hash
  sunucunun canonical istek temsilinden ürettiği tam 32 byte'tır; oyuncunun hash'i
  güvenilir değildir. `request_kind`: 1 purchase, 2 withdraw, 3 deposit, 4 close.
  `status`: 1 committed, 2 rejected. SQL transaction henüz bitmeden status 1'in
  game'e başarı cevabı olarak gönderilmesi yasaktır. Hash/kind/arg uyuşmazlığında
  aynı ID ile farklı iş reddedilir; sonuç parası/revision'ı tekrar ödeme değildir.
- `offline_shop_escrow`: aynı asıl item ID'si ve aynı ilan tek rezervasyona sahiptir.
  Asıl item row'u korunur; blob kopyasından yeniden item üretmek yoktur.
  `original_window` wire-byte ile SQL ENUM arasında açık mapping gerektirir;
  doğrudan cast varsayılmaz. Revision eşleşmeden taşıma/iade yapılamaz.
- `offline_shop_delivery`: operation journal FK'si ve `(item_id,item_revision)`
  tekilliği aynı sahiplik değişimini iki kez teslim etmeyi engeller. Aynı item'in
  yeni revision ile meşru tekrar satışı mümkündür. Status 0 ready, 1 applied.
  Geçmiş teslim, güncel item row'u silindiyse yeni item üretme yetkisi değildir.
  Item tüketildikten sonra journal/teslim geçmişi kalabilir; item tablosuna silmeyi
  engelleyen FK konmadı. Retention/purge ancak teslim/idempotency ömrü tanımlanınca
  uygulanır; parent journal silinmeden delivery/escrow bağımlılıkları uzlaştırılır.

Blob/hash okunurken MYSQL field length tam 32 olmalı, hedef buffer sıfırlanmalı;
NULL/kesik/uzun değer reddedilmelidir. Mevcut info/search parser'ı bu tabloları
okumaz; V2 journal parser'ı henüz yazılmadı. `BIGINT UNSIGNED` revision/operation
ID 64-bit'tir; SQLResult'ın eski 32-bit insert ID alanı burada kullanılmamalıdır.

## Cache korumasının entegrasyon koşulları

`economy_revision`, `ownership_revision`, `ledger_revision` transaction sonucu ile
aynı commit'te ilerletilir. Eski revision ile player gold UPDATE veya item
UPDATE/DELETE sıfır satır etkilemelidir; bu başarı sayılmaz. Game/DB session,
cache ve GD/DG paketleri aynı revision'ı taşımalı; pending/uncertain işlem boyunca
eski save kabul edilmemelidir. Commit sonrası cache yeni snapshot ve game ack ile
uzlaştırılmadan serbest bırakılmamalıdır. Counters taşarken mutation reddedilir.

Mevcut `CItemCache::OnFlush` REPLACE yolu revision'ı sıfırlayabilir ve
`CPlayerTableCache` koşulsuz gold yazabilir. Sadece yeni kolon eklemek onları
korumaz. Runtime write paths, queued eski save'ler ve relog/load aşamaları
revision guard/fence kullanmadan V2 açılamaz. Bu kod geçişi sonraki adımdır.
Geçiş kapsamı yalnız cache flush değildir: `QUERY_PLAYER_SAVE`, `QUERY_ITEM_SAVE` /
`PutItemCache`, `QUERY_ITEM_DESTROY` içindeki cache bulunmadığında yapılan ID-only
DELETE ve character-delete toplu item yolu da revision/ownership sözleşmesine
uymalıdır. Cache'i boşaltmak bu doğrudan SQL fallback'lerini tek başına korumaz.

Commit cevabı kaybında worker `Unknown` döner. Journal'da anlık "satır yok"
okuması da eski transaction'ın henüz bitmediği durumu dışlamaz. Aynı operation
kimliğiyle lock/unique-conflict uzlaştırması yapılmalı; işlem kesinleşmeden yeni
operation ID, refund veya item teslimi yoktur. Bu resolver henüz uygulanmadı.

## Doğrulama

Yerel migration ad/kopya kontrolü 6/6 geçti. Kaynak `d2bbaa12` için
[CI 37658225776](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37658225776)
MariaDB baseline + 001–006 uygulamasını geçti. 006 testleri legacy row korunması,
InnoDB engine, geniş operation ID/revision/tarih, hash uzunluğu, duplicate
journal/delivery, kaynak item tekilliği, stale revision UPDATE/DELETE ve rollback
kontrollerini geçti. Gerçek worker yarış/rollback/kuyruk testleri de geçti.
Linux game+db derlemesi de aynı CI'da geçti. Sonraki teslim commit'i yalnız
doğrulama belgelerini günceller; test edilen kaynak `d2bbaa12` olarak kalır.
Bunlar SQL sözleşmesi testleridir;
üretim cache/protokol/journal replay veya canlı oyun testi sayılmaz.
