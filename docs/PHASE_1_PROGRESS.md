# FAZ 1 — ilerleme ve doğrulama

Branch: `codex/phase-1-teknik-borc`; [taslak PR #2](https://github.com/CeyhunOzcorapsiz/M2DEV/pull/2).
FAZ 0 PR #1 kullanıcı tarafından merge edildi; PR #2 tabanı main oldu.
Claude review 8 Ekim'de kullanıcı isteğiyle yeniden etkinleştirildi. Yerel review
`61d2b7fd` için engelleyici bulgu bulmadı; sonraki kaynaklar ayrıca incelenmelidir.
Bu kayıt FAZ 1'in tamamlandığı anlamına gelmez. Codex merge etmez.

## 1-D: 300 seviye teknik temeli

- Sunucu `TMobTable::bLevel` artık `uint16_t`. Game ve DB aynı ortak tanımı kullanır;
  boot paketinde struct boyutu zaten doğrulanır. Mevcut karakter seviye paketleri
  16/32 bit olduğundan yeni CG/GC header gerekmez.
- İstemci ve DumpProto aynı `GameLib/MobProtoFormat.h` kaydını kullanır.
  DumpProto yeni `MMP2` dosyalarında 336 byte kayıt yazar. İstemci eski `MMPT`
  dosyalarındaki 335 byte kaydı, level alanını genişleterek okuyabilir.
  Skill level alanları 8 bit kalır. Yeni mob element alanı bu değişikliğe eklenmez;
  FAZ 10 içerik modeli belirlenirken ele alınacaktır.
- Proto yükleme, dosya/LZO başlığı, adet, açılmış uzunluk ve şifreli uzunluğu
  dekompresyon öncesinde kontrol eder; kesik dosya ve tekrarlanan vnum reddedilir.
  DumpProto `--verify-mob <dosya>` ile eski/yeni dosyaları doğrulayabilir ve başarısız
  doğrulamada sıfırdan farklı çıkış kodu döndürür. Şifreli LZO açılması da sınırları
  koruyan API'yi kullanır.
- EXP hesabındaki oyuncu seviyesi 255'e kırpılmaz. Delta indeksi 0–30 arasına
  alınır; EXP katsayı/bonus çarpımları 64 bit ara değerle hesaplanır ve 0–INT32_MAX
  arasına alınır. Normal bonusların mevcut tam sayı yuvarlama sırası korunur.
- Mevcut stat tavanı korunur: 125 seviyede toplam 372 puan. 125'in EXP adımlarında
  artık fazladan 3 puan verilmez; sıfırlama da aynı kuralı kullanır. 126–300 arasında
  level stat puanı eklenmez. Paragon puanları FAZ 3'ün ayrı sistemidir.

Migration eklenmedi. `001_level300.sql` karakter/log seviyelerini zaten genişletir;
mevcut `mob_proto.level` SMALLINT alanı 300'ü saklayabilir. Yeni bir sistem veya
feature flag eklenmez; mevcut seviye altyapısı düzeltilir.

### Yerel kanıt

- MSVC x64 Release `game` + `db`: geçti.
- `tools/tests/phase1` CTest: geçti. 255/256/300 ve 16 bit uç değerler, EXP taşması,
  stat tavanı, eski kayıt dönüşümünde sonraki alanların korunması ve bozuk başlıklar.
- DumpProto MSVC x64 Release: geçti.
- `check_dump_proto.py`: geçti. Gerçek araçla 255/256/300 metin → şifreli LZO → kayıt
  dönüşümü; kesik/bozuk dosyanın reddi; mevcut 17 `MMPT` locale proto dosyası.
  Geçersiz seviye metni de başarısız çıkış koduyla reddedilir ve mevcut proto korunur.
- `tools/ci/check_migrations.py --check-only`: mevcut 5 migration'ın numara/kopya
  kontrolü geçti. Bu komut SQL'i bir veritabanına uygulamaz.
- İstemci MSVC x64 Release `UserInterface`: geçti. Mevcut Python static library'de
  eksik PDB için LNK4099 uyarıları vardır; link başarıyla `Metin2_Release.exe` üretti.
- Linux game/db + MariaDB'de baseline ve 5 migration: [CI 37513617102](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37513617102)
  `0ed37530` kaynak revizyonunda geçti. Sonraki teslim ekleri yalnızca proto
  doğrulama aracında satır geçerliliği/hata kodu, LFS kontrol aracı ve bu doğrulama kaydıdır;
  sunucu/migration kaynakları değişmez.

### Dağıtım ve kalan elle testler

1. Game ve DB'yi aynı revizyondan birlikte derleyip yeniden başlat.
2. Yeni istemciyi dağıt. Eski `MMPT` protoları yeni istemcide çalışmaya devam eder.
3. 256–300 mob seviyeleri için yeni DumpProto ile `share/conf/mob_proto.txt` ve
   ilgili `mob_names_*.txt` dosyalarından locale protolarını yeniden üret. Eski
   istemci `MMP2` okuyamaz; istemci/proto dağıtımını birlikte yap.
4. GM ile 255/256/300 mob ve karakterde EXP/hasar gösterimini, stat sıfırlamayı,
   relog/kanal geçişini ve `_start_server.bat`/syserr kontrolünü tamamla.

Oyun içi elle testler ve sunucu açılış testi henüz yapılmadı. Derlenen binary'ler
bu aşamada canlı sunucu/istemci dosyalarının üzerine kopyalanmadı.

## 1-LFS: dağıtım politikası

Yeni revizyonlarda tüm `*.lib`, `*.pdf` ve `m2dev-client/Metin2.exe` Git LFS kullanır.
Eski commit'ler yeniden yazılmaz. Gerekli istemci kütüphaneleri `git lfs pull` ile
alınır; Linux CI `lfs: false` ile yalnızca kaynaklardan game/db derlemeyi sürdürür.
Metin2.exe'nin içeriği güncellenmedi; bu değişiklik onun saklanma biçimini değiştirir.

İstemci temiz checkout'unda `**/build/` tarafından dışlanan zstd CMake kaynakları
da `.gitignore` istisnasıyla version control'e eklenir. Bunlar generated build
çıktısı değil, vendor sürümünün 18 CMake kaynak dosyasıdır.

Remote'a 10 yeni LFS nesnesi (68 MB) yüklendi; daha önce LFS'te olan Python library
korundu. Yerel `git lfs fsck --objects` geçti. `check_lfs_clone.py` ayrı, boş LFS
cache'i olan temiz sparse clone'da 11 nesneyi remote'dan indirip SHA256 kontrolü
yaptı: 11/11 geçti (172.540.688 byte). İlk indirme beş dakikalık sınırı aştığı için
aynı temiz clone'da tamamlandı; kontrol aracı indirme sınırını 15 dakikaya çıkarır
ve `--resume-clone` destekler. Tam-repo fsck sparse clone'daki normal Git bloblarının
eksikliğinde çalışmadığından, sparse test doğrudan her LFS OID'sinin SHA256 değerini
kontrol eder; tam çalışma kopyasında `git lfs fsck --objects` ayrıca geçmiştir.

## 1-B ilk adım: DB core araması ve süre kontrolü

- Market araması `GD 0x9060` / `DG 0x9160` üzerinden DB core'un ReturnQuery
  kuyruğunda çalışır. Game thread'indeki arama DirectQuery'si kaldırıldı.
- İstemci arama/yenileme düğmeleri `CG 0x0803` / `GC 0x0812` kullanır.
  Ortak packed wire tanımı sabit genişlikli alanlar, en çok 40 satır ve 32 Unicode
  karakteri taşıyacak 128 byte anahtar alanı içerir. Paket boyutu/sonlandırıcı,
  satır sayısı ve durum değeri doğrulanır. Flag: `ENABLE_OFFLINE_SHOP`.
- Tam unsigned sayısal anahtar vnum eşitliğiyle ve mevcut migration 004 indeksini
  kullanarak aranır. Metin anahtarı pazar/sahip adında aranır; SQL literal hex
  kodlanır. Boş arama en yeni aktif ilanları getirir.
- Sıfır süreli ve süresi dolan pazar aramada görünmez. Satın almanın SELECT ve
  koşullu DELETE adımları DB saatine göre süreyi ayrı ayrı kontrol eder; aramadan
  sonra süresi dolan ilan alınamaz. Süresi dolan item silinmez; sahibinin kapatma
  akışıyla geri alması korunur. DB etkilenen satır kontrolü SQL hata kodunu da kapsar.
- Game oyuncu başına saniyede bir arama kabul eder. Handle, PID, tekil istek sıra
  numarası ve 30 saniyelik cevap ömrü; geç, sırası değişmiş veya relog öncesi
  cevapların yeni ekrana uygulanmasını engeller. DB peer kopsa da sorgu context'i
  serbest bırakılır. DB hata cevabı istemcide mevcut sonuçları temizlemez.

Yeni migration yok; mevcut 003/004 şeması kullanılır. Game, DB, istemci binary'si
ve `assets/root/game.py` / `uiofflineshop.py` aynı revizyondan birlikte dağıtılmalı.
Eski `/offline_shop search` girişinin geçici köprüsü aynı async yolu kullanır;
market sonucu artık chat command ile gönderilmez. Info/open/close/buy/withdraw
chat girişleri ve mutasyon DirectQuery'leri bu adımda henüz taşınmadı.

### Doğrulama

- MSVC x64 Release game + db: geçti.
- CTest: 2/2 geçti; seviye/proto testine ek olarak vnum sınırları, sayısal anahtar
  reddi, süre dolma eşitliği, 32 bit tarih taşması ve wire düzeni doğrulandı.
- `check_offline_shop_ui.py`: gerçek UI metotlarıyla tipli arama, Unicode anahtarı,
  boş arama, flag kapalı native binding ve DB hata cevabı testleri geçti.
- Python dosyaları AST/sözdizimi kontrolü: geçti. Migration kopya kontrolü: 5/5 geçti.
- MariaDB 10.11 CI: baseline + 5 migration ve aktif/vnum filtresi, arama–claim
  arasında süre dolumu, geniş tarih toplamı ve sahibin süresi dolan eşyayı geri
  alması assertions geçti: [CI 37519741374](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37519741374),
  kaynak revizyonu `a601a19d`. Aynı çalışmada Linux game/db derlemesi de geçti.
  Sonraki teslim commit’i yalnızca bu doğrulama kaydını günceller; kaynaklar aynıdır.
- İstemci MSVC x64 Release UserInterface: geçti. Mevcut Python library eksik
  PDB uyarıları linki engellemiyor. Kesin GC frame uzunluğu ve geçersiz UTF-8
  metni güvenli gösterme koruması son derlemede bulunur.

### Sonraki adım ve elle test

1-B tamamlanmadı. Satın alma/satıcı kasası tek transaction'a alınmalı; oyuncu
Yang/item cache'leri, DB/game kopması ve kalıcı işlem kaydı birlikte ele alınmalı.
Sonra withdraw, deposit, close/info akışları DB core'a ve tipli paketlere taşınmalı.
Bu iş bitmeden iki alıcı yarışı, SQL hata telafisi ve crash/relog güvenliği için
kabul kriteri işaretlenmez. Mevcut ayrı seller-credit yazmasının hata riski sürüyor.

Elle bekleyenler: iki kanal üzerinden vnum/ad/boş arama; UTF-8 adlar; aramadan sonra
süre dolan ilanı alma; dolan eşyayı geri alma; hızlı arama, DB kopması ve relog;
_start_server.bat açılışı/syserr. Canlı binary'lere kopyalama yapılmadı.

## 1-B ikinci adım — kendi pazar bilgisi, 7 Ekim

`SendMyShopInfo` içindeki üç game-thread SQL okuması kaldırıldı. DB core
ReturnQuery kuyruğunda owner PID ile tek bounded LEFT JOIN sorgusu çalışır.
Kasa, başlık, kalan süre ve bütün item satırları tek snapshot'ta gelir.
CG/GC `0804/0813`, GD/DG `9061/9161`; ortak packed wire fixed-width tiplerdir.
CG 4, GC 4665, GD 8, DG 4669 byte; en fazla 256 item satırı. SQL 257. satırı
görürse kırpmak yerine DB hata durumu döner. Başlık boşluk/underscore kimliği
korunur; client yanlış UTF-8'i güvenli replacement ile gösterir.

Handle/PID/tekil sıra ve 30 saniye TTL, geç/relog öncesi cevabı eler. Kullanıcı
info isteği saniyede bir; sunucunun open/close/withdraw sonrası yenilemesi bu
limiti bypass edip önceki cevabı geçersiz kılar. Kayıtsız pazar ve kasası kalan
boş ledger başarıdır; bozuk/taşan/hatalı DB cevabı eski ekranı korur. Eski
`/offline_shop info` girişi aynı async yolu çağırır; cevabı artık chat değildir.

MSVC Release game+db ve UserInterface geçti. CTest 4/4: önceki iki regresyon,
info wire/süre/para sınırları ve üretim DB query/parser/game session metotlarını
izole adapterlerle çalıştıran callback testi. SQL hata/bozuk field/kayıtsız/boş
ledger/256+1 satır/peer kopması/eski PID-sıra/TTL/clock wrap doğrulandı. Gerçek
UI metotlarıyla native binding yokken güvenli davranış, tipli info, 64-bit kasa/
süre ve DB hata koruması geçti. İzole adapter testi gerçek MariaDB veya oyun turu
değildir; MariaDB production SQL assertions hafif CI'a eklendi.

Kaynak `832a307c` için [CI 37618421759](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37618421759)
Linux game+db derlemesi ve MariaDB baseline + bütün migration testlerini geçti.
Üretim info SQL'i geniş kasa/tarih, boş ledger, süre dolumu ve owner isolation
senaryolarıyla doğrulandı. İlk CI'da SQL testinin sahte saat değeri MariaDB'nin
desteklediği aralığı aştı; yalnız test saati düzeltildi, üretim sorgusu değişmedi.

Yeni migration yok; mevcut 003/004 kullanılır. Game/db/istemci binary ve
`game.py`/`uiofflineshop.py` eşleşen revizyonla birlikte dağıtılmalıdır. Karışık
eski/yeni binary dağıtımı doğrulanmadı. Full flag kapalı native derleme, quest,
canlı `_start_server.bat`/syserr ve oyun testleri çalıştırılmadı; review ertelendi.
Satın alma/satıcı kasası transaction'ı ve diğer mutasyonlar henüz düzeltilmedi;
bu bilgi akışı onların crash/dupe güvenliğini sağlamış sayılmaz.

## Bekleyen FAZ 1 işleri (güncel)

L1 item destroy ilk düzeltmesi: eski PID yeni cache sahibini silemez, mismatch
SQL fallback'e düşmez. Cache flush DELETE revision geçişi henüz yapılmadı.
Cache'siz inventory/equipment/DS/belt delete PID, safebox/mall delete hesap ID'si
(player.account_id) kontrol eder. PID 0 yalnız owner 0'a dokunabilir. Yeni ortak
query builder actual DB handler yoluna bağlandı; paket boyutu değişmedi,
istemci/game protokol değişikliği veya yeni migration yoktur. Native CTest 7/7
geçti; gerçek handler izole cache/SQL adapter'iyle çalıştırıldı. MariaDB CI probe'u
gerçek builder SQL'lerini stale owner ve account/PID ayrımı için çalıştırır.
Bu, tam revision/session fence veya player gold/REPLACE güvenliği değildir.
Son kaynak `ed31d800` için MSVC game+db ve native CTest 7/7 geçti.
[CI 37661489983](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37661489983)
MariaDB baseline + 001–006 ve gerçek builder SQL probe'larını geçti: stale owner,
PID 0, safebox/mall account eşlemesi ve aynı sayısal PID/account domain ayrımı.
Linux game+db derlemesi de aynı CI'da geçti. Sonraki teslim commit'i yalnız
doğrulama belgelerini değiştirir; test edilen kaynak `ed31d800` olarak kalır.
Cache flush için yalnız current owner/window şartı uygulanmadı: cache'teki
unflushed bir meşru taşıma DB snapshot'ından farklı olabileceğinden ghost item
oluşturabilir. Flush/delete/REPLACE'in tam revision geçişi ve aynı PID'nin eski
oturum istekleri halen açık. Hedef binary/DB/root ve canlı kurulum değiştirilmedi.

Kullanıcı hedefi yerel gerçek oyun kurulumu olarak belirledi:
`C:\Users\Ceyhun\Desktop\M2DEV`. Güncel sıra ve gerçek tamamlanma ölçütü
[LIVE_IMPLEMENTATION_PLAN.md](LIVE_IMPLEMENTATION_PLAN.md). Hedef source checkout
FAZ 0 main `1bd16519`; açık PR'lar deploy edilmiş sayılmaz. Startup helper'ında
başarısız/erken kapanan core için hata sonucu, canlı PID filtreleme ve headless
mod eklendi. Dört kontrollü süreç testi geçti; gerçek DB/core/login testi değildir.
Bu yalnız launcher/belge adımında C++/istemci ve SQL değişmedi; native/CI derlemeleri
tekrarlanmadı. Hedef binary/DB/pack veya main checkout değişikliği yapılmadı.

Migration 006 hazırlandı: InnoDB player/item, kalıcı operation/escrow/delivery ve
revision alanları. Plan/görev numaraları bağımlılık sırasına göre 007–012'ye
kaydırıldı; uygulanmış 001–005 aynıdır. Ad/byte-kopya kontrolü 6/6 geçti.
[Migration bakım kapısı](OFFLINE_SHOP_V2_SCHEMA_DEPLOYMENT.md): offline yedekli
uygulama gerekir; legacy ilan source ID'si tahmin edilmez. Canlı DB'ye uygulanmadı.
Runtime cache/save fence ve idempotency resolver halen bekliyor.
`d2bbaa12` için [CI 37658225776](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37658225776)
MariaDB baseline + 6 migration ve yeni schema probes'ı geçti; gerçek worker
yarış/rollback/kuyruk testi de geçti. Yeni yerel C++/istemci derlemesi bu yalnız
şema/belge adımında tekrarlanmadı; önceki native sonuçlar kendi revizyonları içindir.
Linux game+db de aynı CI'da geçti. Sonraki teslim commit'i yalnız belgedir;
test edilen kaynak `d2bbaa12` olarak kalır.

7 Ekim transaction altyapısı: DB'de bağımsız bağlantı/thread, bounded queue,
64-bit etkilenen satır kontrolü ve commit belirsizliği sonuçları eklendi.
`ENABLE_OFFLINE_SHOP_TRANSACTIONS` varsayılan kapalı; üretimde worker oluşturulmaz.
6/6 native test ve MSVC game/db flag açık/kapalı derlemeleri geçti. Gerçek MariaDB
worker fixture testi [CI 37621001989](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37621001989)
üzerinde geçti (kaynak `9bc11519`): iki alıcı yarışı, tek teslim/Yang toplamı,
SQL hata rollback'i, kuyruk sınırı ve shutdown. Bu adım legacy satın
almayı değiştirmez; ayrıntı ve entegrasyon önkoşulları aşağıdaki sözleşmededir.
CI'ın worker flag açık Linux game+db derlemesi de geçti. Sonraki teslim commit'i
yalnız doğrulama belgeleridir; test edilen kaynak `9bc11519` olarak kalır.

Mutasyon önkoşulları [transaction sözleşmesinde](OFFLINE_SHOP_TRANSACTION_CONTRACT.md)
kaydedildi: kaynak player Aria/item InnoDB, asıl ilan item ID'si eksik ve DB
cache/save sırası atomik sonuçla birlikte çözülmeli. Bu sözleşme aktif transaction
veya canlı DB engine doğrulaması değildir.

- 1-B: Arama/expiry ilk adımı uygulandı; mutasyonların DB core/async ve tipli
  paketlere taşınması, kalıcı işlem/cache koordinasyonu ve yarış/hata telafisi bekliyor.
- 1-C: Battle pass v2 CG/GC, ilerleme hook'ları ve tekrar ödül koruması.
- 1-E: Ortak reroll kuralları, aktif oyuncu pulse'ları, Alternative Arts ayarı.
- FAZ 1 bütünleşik oyun testleri. Claude review, kullanıcının isteğiyle en sona ertelendi.

### L1 PLAYER_SAVE oturum koruması — 7 Ekim

`ENABLE_PLAYER_SAVE_SESSION_GUARD` varsayılan açık DB derleme seçeneği eklendi.
Üretim cache ve SQL load yolları başarılı girişte `(game peer, descriptor handle)`
bağlar; eski oturumun save'i `PutPlayerCache` öncesinde reddedilir. Load hesabın
bağlı olduğu peer'den gelmeli; bu kontrol flag kapalıyken de geçerlidir. Eski peer
silinmesi yeni peer'e taşınmış bağı kaldırmaz. DB reconnect SETUP oyuncu/descriptor
kimliği taşımadığı için bağı olmayan PID'nin legacy save'i kabul edilir; kalıcı
epoch/revision ve item save/flush koordinasyonu halen bekliyor.

- Native CTest 9/9 geçti: gerçek PLAYER_SAVE/RESULT_PLAYER_LOAD adapter'ı, flag
  açık/kapalı, aynı core relog, farklı core/eşit handle, eski save, peer temizliği,
  invalid bind ve reconnect uyumu. Adapter dış bağımlılıkları taklit eder; gerçek
  oyun relog/core testi değildir.
- MSVC x64 Release game/db flag açık ve kapalı geçti; yerel build ayarı tekrar açıldı.
- Yeni migration/paket yok. İstemci/quest ve gerçek startup/login/syserr bu adımda
  çalıştırılmadı; Desktop hedefe binary/DB/pack dağıtımı yapılmadı.

Kaynak `ecb094b7` için [CI 37665659498](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37665659498)
Linux game/db ve MariaDB baseline + 001–006 migration/worker regresyonlarını geçti.
Sonraki teslim commit'i yalnız doğrulama belgeleridir; bu kaynak için istemci,
quest ve gerçek oyun testleri çalıştırılmış sayılmaz.

### İlk yerel runtime dağıtımı — 7 Ekim

FAZ 1 game/db/client + root/proto/pack seti Desktop hedefe yedekli aktarıldı,
47 dosyanın SHA256 eşleşmesi doğrulandı. MSVC UserInterface/DumpProto/PackMaker
tekrar derlendi. 16 mob proto verify geçti, BR legacy korundu. Yeni SQL uygulanmadı;
transaction OFF/session guard ON. Fiziksel DB yedeği ardından iki bozuk log tablosu
onarılıp dört schema SQL dump'ı alındı; restore tatbikatı yoktur.
DB/auth/CH1/CH99, beş port ve kullanıcıdan login ekranı kanıtı var. Karakter
login/harita/relog/restart yapılmadı. Syserr lag kayıtları, CH1 360/361 map izni,
prototype UI ve baseline PvP kapatılması açık; global yayın hazır sayılmaz.
[Manifest](deployments/2026-10-07-phase-1-local.json) ve
[kaynak audit'i](SOURCE_AND_GLOBAL_AUDIT.md) gerçek teslim kapsamını kaydeder.

### PvE runtime politikası ve Celestial map izni

`ENABLE_PVE_ONLY` game ve istemci CMake'de varsayılan açıktır. PC→PC attack,
lonca/arena kısayollarından önce reddedilir; doğrudan Damage on-hit hook öncesinde
engellenir. Öz hasar ve mob→PC/PC→mob korunur. Düello kaydı ve lonca savaş isteği
oluşturulmaz; PC PK modu Peace/Protect ile sınırlandırılır. Parti yardım becerileri
değiştirilmedi. İstemci flag'i app modülünden UI'a aktarılır; düello/avenge/accept
düğmeleri, PvP mode ve hotkey kapalıdır. Flag kapalı eski yol korunur; yeni paket
veya DB migration yoktur. Eski admin parola loglaması da kaldırıldı/maskelendi.

Mevcut map 360/361 yalnız MAP_ALLOW_NORMAL'a eklendi; map/drop/quest tasarımı
değişmedi. Bu haritalarda giriş/farm/zindan clear kabul testi halen gereklidir.
Native CTest 11/11 ve dört üretim UI metodu testi geçti. Adapter testinde gerçek
battle/PK/CanStartWar fonksiyonları; Damage/duel/war request'in hook öncesi prefix'i
çalışır, tam combat/HP ve canlı oyuncu düellosu test edilmiş sayılmaz. MSVC game/db ve
istemci flag açık/kapalı derlemeleri geçti; yerel build ayarı tekrar açık. Kaynak
`e43cd743` için [CI 37678261340](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37678261340)
Linux game/db ve MariaDB baseline + 001–006/worker testleri geçti. `3a8e610d`
yalnız lonca UI korumasını ekledi; dört UI testi bu revizyonu kapsar.


### PvE hedef teslimi ve gerçek ekran kontrolü — 7 Ekim

Desktop hedefe 18 runtime dosyası yedek + SHA256 doğrulamasıyla dağıtıldı.
Auth/CH1/CH99 normal shutdown ile yeniden açıldı; uyumlu DB core korundu.
Migration uygulanmadı. Normal kanal 1–4 config'lerinde 360/361 map izni var;
gerçek harita giriş/farm/clear testi açık. Yaklaşık 60 saniyelik boşta kontrolde
üç core'un toplam 90/90 IS_SERVER_UP cevabı YES; medyan 31.1–31.3 ms, en yüksek
47.49 ms. Bu testte üç syserr boştu; önceki 32–39 saniye lag'in nedeni çözülmüş
veya yük altında performans doğrulanmış sayılmaz.

Kullanıcı giriş ekranından sonra karakteri haritaya yükledi. Computer Use gerçek
CH1 haritasında karakteri ve yaratıkları gösterdi; tıklamalar `failed to activate
captured window` hatasıyla başarısız. Otomatik yürüme/combat/envanter testi yapılmış
sayılmaz. Karakter girişinde CH1 syserr'e loginlog2.is_gm için integer/Y uyumsuzluğu
düştü; boşta syserr sonucu oyunculu testi kapsamaz. Modern UI PR #3–#9 hâlâ bu
teslimde yoktur; görülen Alternative Arts/loot ekranı mevcut baseline'dır.

[PvE teslim manifest'i](deployments/2026-10-07-phase-1-pve.json).


### Gerçek login logu düzeltmesi — c200a773

Karakter girişinde görülen `loginlog2.is_gm` integer/Y uyumsuzluğu düzeltildi:
GM/normal oyuncu artık 1/0 yazılır. Integer `playtime` için TIMEDIFF yerine
TIMESTAMPDIFF(SECOND) kullanılır; 25 saatlik oturum HHMMSS sayısına dönüşmez.
Mevcut baseline şema korunur; migration yok. MSVC game derlemesi ve üretim
sorgu metinleriyle strict MariaDB geçici tablo testi geçti (GM/normal insert,
90061 saniye logout). Test kalıcı oyuncu/log tablolarına yazmadı.

Yedi game EXE'si yedek + SHA kontrolüyle Desktop'a aktarıldı; auth/CH1/CH99
normal shutdown ve yeniden açılış sonrası YES, üç açılış syserr'i boş. DB/istemci
korundu. Sonraki kontrol gerçek GM girişini doğruladı; normal çıkış testi bekliyor.
[Manifest](deployments/2026-10-07-phase-1-login-log.json).
[CI 37681702119](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37681702119)
MariaDB migration testini geçti; çalışma iptal edildi. Linux bağımlılık kurulumu
bitmediğinden yeni C++ için Linux derleme sonucu yok; yerel MSVC sonucu geçerlidir.


### İstemci yetki gereksinimi ve güncel canlı kanıt

`d5e6a601` istemci manifest'ini requireAdministrator yerine asInvoker yapar;
Windows güvenlik ayarları değiştirilmedi. MSVC UserInterface geçti, EXE içindeki
manifest doğrulandı. Desktop istemcisi eski EXE yedeği + SHA ile değiştirildi;
doğru çalışma klasöründen açıldı ve sunucu seçim ekranı görüldü. Eski istemci
process restart'ı sırasında CH1 socket_read bağlantı kaybı kaydı oluştu.

Normal yetkili istemcide de Computer Use tıklama ve Return işlemleri `failed to
activate captured window` hatasıyla başarısız. Dolayısıyla yönetici gereksinimini
kaldırmak kontrol aracı sorununu çözmüş sayılmaz; yalnız ekran okuma çalışıyor.
Oyun içi hareket/envanter/combat kullanıcı etkileşimi veya çalışan kontrol aracı
bekliyor. [İstemci manifest'i](deployments/2026-10-07-phase-1-client-invoker.json).

Log düzeltmesi sonrası gerçek GM girişi DB'de 7 Ekim 23:29:05 tarihli is_gm=1
satırıyla doğrulandı; integer/Y hatası yok. Normal logout/playtime kabulü ve
kalıcı item/Yang/relog/kanal/restart turu halen açık.


### 8 Ekim — özgünlük yönü ve Arts oyuncu saatleri

Nihor klasöründe 261 dosyanın uzantı envanteri tekrar incelendi; 50 jinteia/58 pak,
C++/Python/quest kaynak dosyası yok. Nihor sunucu kodu incelenmiş sayılmaz.
[Özgün PvE sözleşmesi](DESIGN_DIFFERENTIATION.md) PR #10'un 24 mühürlük temelini
korur; gerçek Kızıl Tempo dilimi, kaynak/ısı bedeli, kalıcı yazıt teklifleri ve
boss davranışı kabulünü kendi fazlarına bağlar. Yeni mühür/rün combat uygulanmadı.

1-E ilk Arts düzeltmesi: heartbeat içindeki ortak static şarj saati kaldırılıp
karakter state'ine taşındı. Login'de oyuncunun kendi saatinden başlar; 4 saniyede
bir yenilenir, doluyken rezerv biriktirmez, gecikmiş pulse toplu şarj vermez.
Unsigned geçen süre hesabı uint32 saat taşmasını korur. Başlangıçtaki altı şarj
ve relog davranışı değişmedi; kalıcı cooldown güvencesi bu adımın kapsamında değil.
Mevcut ENABLE_ALTERNATIVE_ARTS sisteminde hata düzeltmesidir; paket/DB layout,
istemci veya migration değişmedi. Eski chat HUD dönüşümü ve diğer Arts sınırları
halen 1-E kapsamında bekliyor.

Gerçek Initialize/Remove/AddFlickerCharge/OnHeartbeatPulse fonksiyonları ve state
ile native adapter testi eklendi: farklı giriş saatleri, iki oyuncu, ters pulse
sırası, tam süre sınırı, tekrarlanan pulse, tam şarj, uzun gecikme, saat taşması ve
relog temizliği. CTest 12/12, tam MSVC game/db geçti. Adapter gerçek çok oyunculu
combat testi değildir; yerel runtime ve CI sonuçları ayrı kaydedilir.


8 Ekim Arts runtime teslimi: yedi game EXE kopyası SHA256/yedek ile Desktop'a
aktarıldı. Auth/CH1/CH99 normal shutdown sonrası yeniden YES; üç açılış syserr'i
boş. DB core, istemci, proto ve SQL korundu; migration uygulanmadı. Gerçek iki
Ninja combat/şarj testi bekliyor. [Manifest](deployments/2026-10-08-phase-1-arts.json).
Kaynak `b4bbdfc7` için [CI 37694231419](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37694231419)
Linux game/db ve MariaDB baseline + migration/worker testlerini geçti. Sonraki
commit'ler yalnız belgeleri değiştirir; test edilen C++ b4bbdfc7'dir. Yeni
mühür/rün mekanikleri tasarım aşamasında.


### 8 Ekim — Arts hasar sınırı ve Momentum süre düzeltmesi

Kaynak `8c0c77fb`: Arts katsayıları float→int ve `ATT_GRADE * 3` yerine
64-bit ara hesap, tam sayı yüzdesi ve int tavanıyla uygulanır. Negatif temel
değerden hasar üretilmez. Momentum beş, Frenzy beş yükle sınırlı hesaplanır.
Flicker'ın yerel Momentum çarpanı kaldırıldı; bonus gerçek Damage'in mevcut
OnAttackHit hook'undan tek kez gelir. Örnek 100 saldırı/beş Momentum: 495 hasar,
iki kez 1.65 çarpanı değil. Tam sayı bölmesi aşağı yuvarlar.

Momentum deadline karşılaştırması yedi saniyelik unsigned kalan süreye taşındı;
uint32 saat taşması ve deadline=0 geçerli sürede çalışır, tam bitişte affect/state
silinir. HUD kalan süreyi aynı kuraldan alır, sıfır yükte kalan süre sıfırdır.
Paket layout, DB ve istemci değişmedi; mevcut ENABLE_ALTERNATIVE_ARTS düzeltmesidir.

Üretim fonksiyonlarıyla adapter: timer/HUD sınırları, sıfır deadline, lazy ve
heartbeat expire, actual Flicker→mock Damage→actual OnAttackHit, tek bonus,
int/uint uçları ve sınırlı Frenzy. CTest 12/12; son HUD koşulu ardından ilgili
Arts testi tekrar geçti. Tam MSVC game/db geçti. Mock Damage engine'in bütün
hasar/HP/critical/direnç yolunu çalıştırmaz; genel Damage pipeline'ı tamamen
taşmasız veya canlı combat doğrulandı sayılmaz.

Kızıl Tempo ve diğer yeni çekirdekler henüz uygulanmadı. Arts UseSkill girişinin
normal beceri/SP/cooldown/skill-group doğrulama sırası, güvenli hareket/hedef,
aktif pulse seti ve typed HUD/VFX halen 1-E kapsamındaki açık işlerdir.


8 Ekim Arts hasar/süre runtime teslimi: yedi game EXE yedek + SHA256 ile
Desktop'a aktarıldı, auth/CH1/CH99 normal shutdown sonrası YES ve açılış syserr'leri
boş. DB/client/proto/pack/SQL korundu. Yeni mühür gameplay veya gerçek combat
kabulü değildir. [Manifest](deployments/2026-10-08-phase-1-arts-bounds.json).
C++ kaynak `8c0c77fb` için [CI 37695385816](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37695385816)
Linux game/db ve MariaDB baseline/migration/worker testlerini geçti. Sonraki
commit'ler yalnız teslim belgeleridir; test edilen C++ 8c0c77fb'dir. Sıradaki
Arts işi SP/cooldown/skill-group ve
hareket/hedef doğrulama sırasıdır; diğer FAZ 1 ekonomi görevleri açık kalır.


### 8 Ekim — Arts beceri kabul sırası

Arts artık CanUseSkill/sınıf-group, öğrenilmiş seviye, observer/mount/polymorph,
maden aracı ve normal maliyet/cooldown kapılarından sonra çalışır. Ön kontrol
hedefin aynı haritada, saldırılabilir ve sectree içinde olduğunu doğrular.
Flicker için şarj, 2000 mesafe ve hareket edilebilir iniş noktası gerekir;
diğer hedefli Arts proto hedef mesafesini kullanır (0 eski sınırsız davranıştır).
Başarısız Show şarjı geri verir, Arts hasarı/Momentum üretmez; kabul edilen cast'in
SP/cooldown'u geri alınmaz ve mevcut normal beceri yolu devam edebilir.
Aktif Kasırga normal toggle gibi maliyetsiz kapatılır; açılış normal kapılara tabidir.

Normal skill cooldown reddi artık SP/HP kesmez. Maliyet ve cooldown formülleri
int dönüşümünden önce sonlu, negatif olmayan ve taşmasız aralıkta doğrulanır.
Bu kaynak düzeltmesi Arts kapalıyken de normal beceri maliyet sırasını korur;
yeni gameplay, paket, DB, istemci veya migration değildir.

Gerçek UseSkill/CanUseSkill/TSkillUseInfo ve Arts hedef/iniş fonksiyonlarını
kullanan adapter ON/OFF testleri: sınıf-group, öğrenilmemiş beceri, durum,
yetersiz SP, HP maliyeti, yinelenen cooldown, NaN/sonsuz/geniş maliyet ve süre,
boş/ölü/uzak/başka harita hedefi, sectree/terrain, addon Arts ve Kasırga kapatma.
Gerçek Flicker adapter'ı kapalı zemin/başarısız Show'da şarj/hasarı da sınar.
CTest 14/14 ve tam MSVC Release game/db geçti. Mock servisler gerçek combat
kabulü değildir. TSkillUseInfo genel deadline wrap, relog şarj bypass,
aktif pulse seti, genel Damage sınırları ve typed HUD/VFX halen açık.
Linux CI ve Desktop dağıtım kanıtı bu adımın teslim manifest'inde kaydedilecektir.


Ek kabul koruması: Flicker/Kasırga replacement cast'in legacy hit bütçesi sıfır;
CheckSkillHitCount ek normal saldırı paketini reddeder. Addon Arts normal hit
bütçesini korur. Gerçek CheckSkillHitCount/HitOnce ON/OFF adapter testi dahil
CTest 14/14 geçti; SP/cooldown kaydı ikinci normal hasara izin vermez.


8 Ekim Arts kabul sırası son runtime teslimi: kaynak `61d2b7fd` (maliyet/hedef
kapısı `8d60c3a3` ve ek legacy hit guard). Yedi game EXE SHA256/yedek ile Desktop'a
aktarıldı; DB/client/proto/SQL korundu. Auth/CH1/CH99 normal shutdown sonrası
YES; üç ardışık readiness turu 9/9. Auth/CH1 syserr boş; CH99'da açılış sırasında
tek socket_read bağlantı kaybı satırı (130 byte) var, sebebi doğrulanmadı ve takip
turunda artmadı. Bu yüzden bütün syserr'ler temiz sayılmaz. Gerçek combat testi
bekliyor. [Manifest](deployments/2026-10-08-phase-1-arts-gate.json).
Kaynak `61d2b7fd` için [CI 37699508881](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37699508881)
Linux game/db ve MariaDB baseline/migration/worker testlerini geçti. Sonraki
teslim commit’i yalnız belge/manifest değiştirir.
