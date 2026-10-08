# M2DEV — yerel oyunda çalışan sürüme geçiş planı

7 Ekim 2026. Tasarım kapsamı [MASTER_PLAN.md](MASTER_PLAN.md), ayrıntılı faz
kriterleri [tasks/](tasks/README.md). Hedef kullanıcı tarafından doğrulandı:
`C:\Users\Ceyhun\Desktop\M2DEV`. Bu bir yerel oyun kurulumu; uzak oyuncu sunucusu
olarak değerlendirilmedi. Mevcut `IMPLEMENTATION_PLAN.md` ayrı çalışma notudur,
bu plan onu değiştirmez.

## Tamamlanma kuralı

Bir görev ancak gerçek game/DB/istemci akışına bağlı, eşleşen binary/paket/root/
asset/config/migration ile hedefte çalışmış ve kabul senaryoları kanıtlanmışsa
**yerelde doğrulandı** olur. Katalog, mock ekran, derleme, test fixture'ı veya
flag arkasındaki kullanılmayan sınıf tek başına tamamlanma değildir. UI butonu
gerçek sunucu sonucunu gösterir; placeholder ödül/boss/işlem başarıları kullanılmaz.
İşler `planlandı → uygulandı → entegre edildi → yerelde doğrulandı` olarak izlenir.
PR/review durumu ayrıca tutulur; Codex PR merge etmez, main'e push etmez.
Claude review 8 Ekim kullanıcı isteğiyle yeniden aktif; güncel head üzerinden sürer.

## Yapılan işler ve mevcut fark

| İş | Kanıtlı durum | Yerelde doğrulanması gereken |
|---|---|---|
| FAZ 0, referanslar, master plan | Yerel checkout main `1bd16519` | Yeni geliştirmelerin dağıtımı değildir |
| İş birliği altyapısı | PR #1 açık | Review/merge kararı ayrı |
| FAZ 1 level/proto/EXP/stat, LFS | PR #2 kaynak ve native/CI testleri | Oyunda 255/256/300, relog ve eşleşen proto |
| Pazar arama ve kendi pazar bilgisi | PR #2 async DB + CG/GC, testler geçti | Yerel binary/root birlikte dağıtımı, gerçek oyun testleri |
| Transaction worker | PR #2, gerçek MariaDB fixture testi geçti | Üretimde oluşturulmaz; business builder/protokol/cache bağlantısı eksik |
| Migration 006 | CI'da 001–006 geçti | Yerel DB'ye uygulanmadı; bakım/yedek/schema gate gerekli |
| Modern UI00–UI06 | PR #3–#9'da kaynak/asset çalışması | Yerel checkout'a entegre olduğu doğrulanmadı; ekran/DPI/FPS/etkileşim turu eksik |
| Mühür V2 | PR #10 katalog ve build kural temeli | Item/equip/UI/combat/persistence yok; faz 3/4 bağımlılıkları açık |
| FAZ 1 battle pass, switchbot/Arts geçişi | Bekliyor | Sunucu olayları, maliyet/ödül/relog testleri |
| FAZ 2–4 ve 6–12 | Bu akışta canlı tamamlanma kanıtı yok | Faz sırasıyla gerçek oyun uygulaması |

Kaynak ve test revizyonları [PHASE_1_PROGRESS.md](PHASE_1_PROGRESS.md) içindedir.
7 Ekim ilk hedef kontrolünde game/db/Metin2 süreçleri ve 3306 listener görülmedi;
bu anlık durumdur, DB kimlik bilgileri veya health testi olarak yorumlanmaz.
Yerel kaynak revizyonu binary revizyonunun kanıtı değildir; SHA manifest gerekir.

## Uygulama sırası

8 Ekim farklılaşma kararı [özgün oynanış sözleşmesinde](DESIGN_DIFFERENTIATION.md).
PR #10'un katalog temeli korunur; yeni gameplay kendi fazına eklenir. İlk gerçek
FAZ 5 dilimi Kızıl Tempo equip + tek combat döngüsüdür; diğer ekoller bundan sonra.
FAZ 1 ekonomi/cache ve Arts kabulü atlanmaz. Nihor klasöründe kaynak kod bulunmadı.

### L0 — kurulum envanteri, açılış ve teslim disiplini

**7 Ekim düzeltmesi:** ilk eşleşen, yedekli geliştirme runtime teslimi L0'da yapılır;
FAZ 1'in tamamının bitmesi beklenmez. L3 bütünleşik faz kabulü olarak kalır. Her
teslimde çalışan ve henüz eksik sistemler ayrıca belirtilir. Global Nihor ×
Celestial × Origins hedefi ve klasör bulguları [audit'te](SOURCE_AND_GLOBAL_AUDIT.md).

1. Hedef source revizyonu, çalışan süreçler, MariaDB sürümü/erişim, DB/schema,
   core executable/config/locale, istemci binary ve root/ETC pack envanterini çıkar.
   Credentials loglanmaz; mevcut oyuncu/veri ve kullanıcı değişiklikleri korunur.
2. Başarısız veya erken kapanan core için startup success yazma. Açılış sonucu,
   süreçler, port readiness ve syserr ayrı doğrulanır; yeni headless test modu hazırla.
3. Her teslim için source SHA + binary/asset SHA256 + flag + migration manifest'i
   oluştur. Ayrı staging'de derle/paketle, geri yüklenebilir yedek al, durmuş core'lara
   eşleşen seti dağıt; eski/yeni root ve wire paketlerini karıştırma.

**Bitiş:** kurulum envanteri ve başarılı/başarısız açılış testi kayıtlıdır. Yalnız
process'in hayatta olması login/map readiness veya oynanabilirlik kanıtı değildir.

### L1 — FAZ 1 pazar cache ve session koruması (sıradaki gameplay işi)

- DB load/save, player cache, item cache, cache'siz destroy ve character-delete
  yollarına revision/session/ownership taşı; eski save yeni sonucu ezemesin.
- Pending/unknown mutation boyunca para/item hareketlerini ve save kabulünü
  sunucuda koordine et. Relog/kanal değişimi aynı fence'i atlayamasın.
- Kalıcı operation ID ayırma, canonical hash ve journal resolver'ı uygula.
  Commit cevabı kaybında yeni token/refund/ikinci teslim yok; aynı işlem uzlaştırılır.
- Worker boot/config ve async sonuç döngüsünü bağla. Şema/engine eksikse V2
  fail-closed; mutasyonu legacy yola sessizce düşürme.

**Bitiş:** üretim koduyla eski player save/item DELETE/REPLACE, DB/game kopması ve
restart testi geçer. SQL revision fixture testi bu kabulü tek başına karşılamaz.

### L2 — FAZ 1 bütün pazar mutasyonlarını gerçek akışa bağla

Satın alma → kasa çekme → ilan açma/deposit → kapatma/expiry iadesi sırasıyla:
CG/GC + GD/DG, sunucu durum/maliyet/sahiplik/antiflag/envanter/cooldown doğrulaması,
tek transaction, tam etkilenen satır kontrolü, journal ve kalıcı teslim. Asıl item
ID ve socket/7 attr korunur. Kasa ve fiyat taşmaları reddedilir. Dolu envanterde
ground-drop veya kayıp yok. Eski chat mutasyon girişleri geçiş sonunda kaldırılır.

**Bitiş:** iki kanal/iki alıcı, purchase-close-expiry yarışı, tekrar paket, SQL
hatası, full inventory, game/DB restart ve kayıp commit cevabında item/Yang audit'i
beklenen tek sonucu gösterir; UI sonucu gerçek GC cevabıdır.

### L3 — kalan FAZ 1 ve ilk yerel oynanabilir teslim

Battle pass: mob/metin/boss/zindan hook'ları, CG/GC, kalıcı progress ve tek ödül.
Switchbot: ortak reroll kuralları, maliyet/antiflag/state, aktif oyuncu pulse'ı.
Arts: aralık/doğrulama ve sonraki mühür için temiz temel. Level 300 gerçek oyun turu.
006 bakım geçişi [deployment belgesine](OFFLINE_SHOP_V2_SCHEMA_DEPLOYMENT.md) göre
yerel DB'de yapılır; eski ilanlar bakımda korunarak kapatılır, source ID tahmin edilmez.

**Bitiş:** eşleşen game/db/client/proto/root/config hedefe dağıtılmıştır; login,
harita, item/Yang, relog/kanal değişimi, restart ve syserr kanıtı vardır. Sorunlu
teslim için veriyle uyumlu geri dönüş hazırdır. Feature flag yalnız gerçek bağlı
ve test edilmiş sistem için açılır; bütün ENABLE_* değerleri körlemesine açılmaz.

### L4 — mevcut modern UI işlerini oyunda tamamla

PR #3–#9'un güncel FAZ 1'e uyumunu ayrı staging'de çöz; commit ve asset manifest'i
tut, aşama PR'larını otomatik merge etme. Envanter/tooltip, HUD/hedef/minimap/parti,
zindan/boss rehberi, grafik/ses/oyun ayarları, sistem dialogları ve pazarı gerçek
oyun verisi/olaylarıyla dene. Font/uzun Türkçe metin/DPI/çözünürlük/klavye/mouse,
disabled/hover/scroll ve FPS turu yap. Asset'in depoda olması client pack'te
yüklendiğini kanıtlamaz. Grafik ayarı gerçek renderer davranışına bağlanır.

**Bitiş:** çalışan istemciden ekran/test kanıtı; bütün aktif butonlar anlamlı
iş yapar, hata/boş/yükleniyor durumları doğru görünür. Yeni boss 3D modeli/animasyonu
ve harita art'ı yalnız UI ekranıyla tamamlanmış sayılmaz; ilgili içerik fazında yapılır.

### L5 — master plan gameplay fazları

| Sıra | Faz ve gerçek teslim | Bitiş için temel oyun kanıtı |
|---|---|---|
| 1 | FAZ 2: 1–300 EXP/rota/sandık/F5/NPC | Yeni karakterle gerçek progression; F5 switchbot çakışması çözülmüş |
| 2 | FAZ 3: Paragon/Yıldız Haritası, migration 007 | XP/puan/build/kapılar sunucuda; relog/restart kalıcı |
| 3 | FAZ 4: 9 attr/küre/gem/ruh, migration 008 | Item/protokol/DB/client ve bütün ticaret yolları 9 slotu kayıpsız korur |
| 4 | FAZ 5: mühür/aura/ruh | Katalog gerçek item/equip/beceri/combat hook'larına bağlı; 3/6 bonus sunucuda |
| 5 | FAZ 7: pet/mastery/artefakt, migration 009 | Pet 1–500, bonus/besleme/serum ve persistence gerçek oyunda |
| 6 | FAZ 6: Göksel Yazıt, migration 010 | Yuva/pasif/teklif/kalem/mastery/focus kalıcı; relog ile teklif yenilenmez |
| 7 | FAZ 8: portal/kehanet, migration 011 | Giriş/instance/kademe/modifikatör ve tek tüketim/ödül |
| 8 | FAZ 9: zindan/boss/ödül sandıkları | Gerçek map, mob/boss AI, giriş, kill/clear ve tek ödül; art/animasyon teslimi |
| 9 | FAZ 10: tılsım/booster/yüzük/gear | Gerçek item drop/üretim/upgrade/bonus ve ekonomi |
| 10 | FAZ 11: sefer/sigil, migration 012 | Instance/takım/hedef/ödül/restart davranışı gerçek oyunda |
| 11 | FAZ 12: wiki/simülasyon/denge | Üretim config'inden doğru bilgi; gerçek combat/drop/ekonomi ölçümü |

Migration bağımlılıkları uygulama sırasına bağlandı: pet FAZ 7, rün FAZ 6'dan
önce gelir; portal 011, sefer 012'yi kullanır. Faz numaraları sistem kimliğidir,
bu iki değişiklik bağımlılık sırasını düzeltir. Yeni migration öncesi kaynak plan
ve task eşleşmesi yine kontrol edilir. No-op migration eklenmez. PvP geliştirilmez.
Her faz kendi PR'ında kalır; canlı doğrulama ve faz kabulü atlanarak sonraki
bağımlı sistem tamamlandı ilan edilmez.

## Son teslim ve durum güncellemesi

Her adımın kaydı: commit/PR, değişen dosyalar, flag/paket/migration/deploy seti,
derleme ve otomatik test, gerçek açılış/login/oyun senaryosu, syserr ve kalan eksik.
Yeni UI screenshot/FPS ve boss/art teslimleri gerçek hedefte ayrıca kanıtlanır.
En sonda Claude yerel diff/derleme/migration/açılış review'u; kullanıcı merge kararı.
Otomatik Claude workflow kullanıcı açılmasını istemeden etkinleştirilmez.

**Şimdi:** L0 envanter ve startup doğruluğu → L1 cache/session fence → L2 gerçek
mutation bağlantısı. Worker/katalog/şema hazırlanmış olması bu adımların yerine geçmez.

İlk L0 uygulaması: `m2dev-server/start.py` başarısız spawn/erken core kapanışını
hata kodu 1 ile bildirir, yalnız hayatta kalan PID'leri kaydeder; PID yazma hatası
da başarısızdır. `--headless` otomatik testte Windows console açmaz. Dört kontrollü
çocuk süreç testi geçti (`tools/tests/check_server_startup.py`); gerçek core/DB
açılmadı, login/port/syserr henüz test edilmedi. Değişiklik geliştirme PR'ındadır;
hedef main checkout'unun startup dosyası/binary/DB'si değiştirilmedi.

L1 ilk gerçek kod düzeltmesi: `QUERY_ITEM_DESTROY` cache'teki sahibin request PID
ile eşleşmesini şart koşar; mismatch'te SQL fallback'e düşmez. Cache flush DELETE'in revision geçişi henüz yapılmadı. Cache'siz DELETE inventory/equipment/DS/belt
için PID, safebox/mall için player.account_id doğrular; PID 0 yalnız owner 0 row'u
silebilir. Bu mevcut üretim yoluna bağlı bir düzeltmedir, opt-in worker'ı gerektirmez.
Üretim handler'ından üretilen native adapter testiyle toplam CTest 7/7 geçti.
MSVC game/db ve [CI 37661489983](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37661489983)
Linux game/db + MariaDB migration/gerçek builder SQL testleri geçti (`ed31d800`).
Tam 64-bit revision/session fence, aynı sahiplikte eski kayıt/reacquire, player gold
save, REPLACE ve character-delete toplu yol henüz çözülmedi. Yerel kurulumda test
edilmeden bu alt adım **yerelde doğrulandı** sayılmaz.

L1 ikinci üretim düzeltmesi: `ENABLE_PLAYER_SAVE_SESSION_GUARD` varsayılan açık.
Başarılı cache/SQL karakter yüklemesi PID'yi game peer + descriptor handle'a bağlar;
sonraki relog/kanal girişinden önceki bağlantının `PLAYER_SAVE` paketi cache'e
yazılmadan reddedilir. Load, hesabın bağlı olduğu peer'i de doğrular. Peer kapanışı
yalnız o peer'in güncel bağlarını temizler. Gerçek PLAYER_SAVE ve SQL load callback'i
ile native CTest 9/9; MSVC game/db flag açık ve kapalı derlemeleri geçti.
DB restart/reconnect SETUP paketi karakter/descriptor kimliği taşımadığından henüz
bağı kurulmamış PID'lerde legacy save kabul edilir. Bu kalıcı revision/epoch veya
item cache/flush fence değildir; L1'in kalan kapsamı sürüyor. Yeni migration/paket
yok; istemci/quest derlemesi ve canlı login/relog testi bu adımda çalıştırılmadı.
Hedef yerel kurulum değiştirilmedi; Claude review ertelenmiş ve PR taslak kalmıştır.
Kaynak `ecb094b7` için [CI 37665659498](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37665659498)
Linux game/db ve MariaDB baseline + altı migration/worker regresyonu geçti.

## Güncel L0 teslimi — 7 Ekim, ilk oynanabilir kurulum adımı

Hedef artık yalnız FAZ 0 binary'si değildir: FAZ 1 kaynaklarıyla eşleşen 47 runtime
dosyası SHA256 doğrulaması ve eski dosya + fiziksel/SQL DB yedeğiyle dağıtıldı.
MSVC istemci/DumpProto/PackMaker derlendi; root ve locale yeniden paketlendi,
16 dil mob proto doğrulandı; BR legacy proto korundu. Session guard açık,
transaction worker kapalı; migration 006 uygulanmadı; modern UI PR'ları taşınmadı.
DB/auth/CH1/CH99 ve beş TCP port hazır. Kullanıcı giriş ekranını doğruladı.

Karakter login/harita/farm/relog/restart ve UI/FPS testleri açık. CH1'de Celestial
360/361 MAP_ALLOW eksik; core'larda 32–39 saniyelik lag gözlendi. İlk gerçek turda
bu iki sorun ve mevcut prototype/GM UI girişleri ele alınır; kaynak envanterinde
tespit edilen baseline PvP yolları da PvE kabulünden önce sunucuda kapatılmalı.
Global yayın öncesi DB ağ/yetki config'i ayrı düzeltilir. İki bozuk log tablosu
fiziksel yedek sonrası onarıldı; restore tatbikatı yapılmadı. Tam faz kabulü yoktur.

[Kaynak/global audit](SOURCE_AND_GLOBAL_AUDIT.md) ·
[Teslim manifest'i](deployments/2026-10-07-phase-1-local.json).


## Güncel PvE hedef teslimi ve gerçek ekran kontrolü — 7 Ekim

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


8 Ekim Arts runtime teslimi: yedi game EXE kopyası SHA256/yedek ile Desktop'a
aktarıldı. Auth/CH1/CH99 normal shutdown sonrası yeniden YES; üç açılış syserr'i
boş. DB core, istemci, proto ve SQL korundu; migration uygulanmadı. Gerçek iki
Ninja combat/şarj testi bekliyor. [Manifest](deployments/2026-10-08-phase-1-arts.json).
Kaynak `b4bbdfc7` için [CI 37694231419](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37694231419)
Linux game/db ve MariaDB baseline + migration/worker testlerini geçti. Sonraki
commit'ler yalnız belgeleri değiştirir; test edilen C++ b4bbdfc7'dir. Yeni
mühür/rün mekanikleri tasarım aşamasında.


8 Ekim Arts hasar/süre runtime teslimi: yedi game EXE yedek + SHA256 ile
Desktop'a aktarıldı, auth/CH1/CH99 normal shutdown sonrası YES ve açılış syserr'leri
boş. DB/client/proto/pack/SQL korundu. Yeni mühür gameplay veya gerçek combat
kabulü değildir. [Manifest](deployments/2026-10-08-phase-1-arts-bounds.json).
C++ kaynak `8c0c77fb` için [CI 37695385816](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37695385816)
Linux game/db ve MariaDB baseline/migration/worker testlerini geçti. Sonraki
commit'ler yalnız teslim belgeleridir; test edilen C++ 8c0c77fb'dir. Sıradaki
Arts işi SP/cooldown/skill-group ve
hareket/hedef doğrulama sırasıdır; diğer FAZ 1 ekonomi görevleri açık kalır.


8 Ekim Arts kabul sırası: normal beceri/grup/seviye/SP/HP/cooldown kapıları,
hedef/map/şarj/iniş kontrolü uygulandı. Cooldown reddi kaynak kesmez; geçersiz
formüller reddedilir. CTest 14/14 (Arts ON/OFF adapter) + MSVC game/db geçti.
Gerçek oyun kabulü, genel cooldown wrap/relog, aktif pulse ve typed HUD açık;
FAZ 1 ve yeni mühür gameplay tamamlandı sayılmaz. Ayrıntı PHASE_1_PROGRESS.md.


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
