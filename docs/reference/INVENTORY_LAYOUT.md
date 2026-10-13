# Envanter — dört sayfa ve kayıt biçimi

Revizyon 03'ün ilk dilimi: dört fiziksel sayfa, kategori sekmeleri ve kanal değişimi
Busy kontrolleri. Malzeme/hesap deposu, sıralama ve Posta Kutusu henüz bu dilimin
parçası değildir. Bunlar aynı fazın kalan işleridir; bu temel PR review/merge
edildikten sonra güncel main üzerinde devam edilir. Faz 3 tamamlanmış sayılmaz.

## Flag ve uyumluluk

`ENABLE_INVENTORY_OVERHAUL` CMake seçeneği istemci ve sunucuda varsayılan OFF.
OFF: iki sayfa/90 hücre, byte grid ve eski 72-byte quickslot blob'u.
ON: dört sayfa/180 hücre, uint16 grid ve 108-byte quickslot blob'u.
Kemer dahil toplam hücre sayısı ON durumda 258; 256 ve 257 kesilmeden taşınır.
Kısayol silme sentinel'i OFF 255, ON 65535. ON durumda hücre 255 kullanılabilir.

Game, auth, db ve istemci aynı flag ile derlenip birlikte dağıtılmalıdır.
GD SETUP'a flag bağımsız `inventoryPages` eklendi: güncel game/db farklı sayfa
sayısıyla bağlantı kuramaz. Eski SETUP veya login listesi boyutu uyuşmazsa peer
kapatılır. Dolayısıyla flag OFF olsa da bu PR'ın game/auth/db ikilileri birlikte
güncellenmelidir. CG/GC quickslot paketleri ON/OFF durumunda farklı boyutludur;
eski ve yeni istemciler aynı dağıtımda karıştırılmaz.

Kategori görünümü eşyanın fiziksel konumunu değiştirmez. Ekipman, malzeme,
tüketim ve diğer kategorileri item proto tipinden okunur. İlk eşleşen sayfa açılır;
seçilen kategoriye uymayan hücreler gizlenir ve etkileşimleri engellenir. Filtreliyken
boş görünen hücreye sürükleme yapılamaz; yerleştirmek için Tümü seçilir.

## Migration ve bakım

`008_inventory_layout.sql` iki dizinde byte olarak aynıdır. Uygulama varsayılan
iki sayfayı korur; kendiliğinden canlı veri dönüşümü yapmaz. `player_deleted`
InnoDB'ye alınır; `player` migration 006'dan beri InnoDB'dir. DDL bakım penceresinde
uygulanır, DDL geri dönüşü transaction değildir: önceden doğrulanmış yedek gerekir.

1. Tüm game/auth/db yazıcılarını durdur; DB yedeğini ve geri yüklemeyi doğrula.
2. İzole gerçek veri kopyasında 001–008 zincirini ve ID/adet/konum karşılaştırmasını
   çalıştır. K1 lansman sıfır kurulum kararı korunur; kullanıcı verisi silinmez.
3. Yeni kurulumda migration'ları uygula; dört sayfa için bakım sırasında
   `CALL player.m2dev_set_inventory_pages(4);` çalıştır.
4. Aynı ON flag ile derlenen tüm ikilileri ve ilgili root/uiscript dosyalarını dağıt.
5. DB metadata sayfa sayısı ile build uyuşmazsa db başlangıcı reddedilir.
   ON durumda tablo postfix'i desteklenmez; sessizce farklı item tabloları dönüştürülmez.
6. Dönüşümü tekrar çağırmak sayfa sayısı zaten aynıysa veri değiştirmez.

`EQUIPMENT.pos` DB'de zaten göreli wear indeksidir: **+90 uygulanmaz**.
Yalnız INVENTORY penceresinde eski kemer aralığı 152–167, 242–257'ye taşınır.
Item ID, sahibi, vnum, count, socket ve attr değişmez. Quickslot'lardaki item
başvuruları birlikte little endian uint16'ya dönüşür; skill/command konumları korunur.
Yanlış blob uzunluğu veya desteklenmeyen eski BELT_INVENTORY satırı dönüşümü
reddeder. Ekipman/reserved aralığında INVENTORY kayıtları otomatik tahmin edilmez.
Transaction, etkilenen kemer satır sayısını ve metadata güncellemesini doğrular.
Herhangi bir hata item/player/player_deleted/metadata güncellemelerini geri alır.

İki sayfaya geri dönüş ancak ek sayfalar boşken ve quickslot başvuruları da
iki sayfaya sığarken `CALL player.m2dev_set_inventory_pages(2);` ile yapılır.
Ardından tüm yazıcılar hâlâ duruyorken OFF ikilileri birlikte dağıtılır. Dolu üçüncü
veya dördüncü sayfayı taşımadan rollback yapmak reddedilir; eşya silinmez.

## Kanal değişimi ek düzeltmesi

Claude'un #28 notu: açık exchange, safebox, kişisel/NPC shop ve offline shop
düzenleme durumları açık Busy kontrolleridir. Offline editor yaşam döngüsü CG
`0x0312` (5 byte, header/length/active) ile taşınır; yeni chat command yoktur.
Yalnız GAME karakteri editor durumunu günceller; onaylanmış kanal geçişindeki
PONG-only kilit editor paketinin durumu geri açmasına izin vermez.
UI durumu bir sahiplik/ödeme yetkisi değildir; gerçek trade/safebox/shop kontrolleri
sunucudadır. Editor kapatılması, sekme değişimi ve Destroy false gönderir.

## Doğrulama

- `tools/tests/overhaul03`: üretim IsEmptyItemGrid/GetEmptyInventory/quickslot ve
  CExchange::CheckSpace ile ON/OFF; gerçek GD SETUP guard ile farklı sayfa sayısı,
  eksik paket/login listesi ve yanlış boyut reddi; son kemer hücreleri, 65535, boyut 0/255,
  çok hücre/sayfa sınırı ve dolu takas. UI testinde gerçek Python yöntemleriyle
  dört sekme/konum/filtre ve gizli hücreye düşürme engeli çalışır.
- `tools/tests/overhaul02`: önceki ayar/bağlantı regresyonları ve yeni Busy/editor
  durumları; bunlar canlı ticaret veya gerçek iki kanal testi değildir.
- `tools/ci/check_inventory_layout.py`: yalnız disposable MariaDB üzerinde
  kimlik/adet/konum roundtrip, göreli ekipman, blob dönüşümü, dolu sayfa rollback
  reddi ve ikinci tabloda bozuk blob sonrası tüm transaction rollback'i.

Canlı kabul öncesi açık testler: gerçek veri kopyası karşılaştırması; dolu çanta,
çok hücre, antiflag, son kemer hücrelerinden kısayol kullanımı, relog/channel/server
restart; açık ticaret/depo/pazar ortasında kanal değiştirme; `_start_server.bat`
ve syserr; 800/1024/1920 çözünürlüklerde kategori paneli ve UI ölçeği.
Bu testler çalıştırılmadan flag yerel oyun dağıtımında etkinleştirilmez.
