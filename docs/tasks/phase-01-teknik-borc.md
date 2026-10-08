# FAZ 1 — Teknik borç

Durum: Geliştirme başladı. 1-D seviye/proto/EXP/stat düzeltmeleri ve 1-LFS dağıtım
politikası uygulandı. 1-B arama/expiry ilk adımı uygulandı; mutasyonlar, 1-C ve 1-E bekliyor. Kullanıcı Claude review'u erteledi.
Derleme ve regresyon kanıtları: [FAZ 1 ilerleme kaydı](../PHASE_1_PROGRESS.md).
Bağımlılık: 0. Master plan kapsamı: §1, §21–22; teknik altyapı; eski Faz B–E.
Branch: `codex/phase-1-teknik-borc`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 1-B Offline shop DB core

L1 ilk production guard: ITEM_DESTROY cache owner/PID eşleşmesini şart koşar,
mismatch SQL fallback yapmaz; cache'siz SQL player/account sahiplik alanlarını
ayırır ve PID 0 owned row'u silemez. MSVC game/db, native 7/7 ve gerçek MariaDB
builder probe'ları geçti (`ed31d800`, CI 37661489983). Linux game/db de geçti.
Tam revision/session fence, cache flush/REPLACE, player gold ve character-delete
geçişi henüz tamamlanmadı.

Migration 006 bu fazın transaction/journal/revision altyapısına ayrıldı.
Paragon 007, dokuz efsun 008, pet 009, rün 010, portal 011, sefer 012 olarak
rezervasyonlar kaydırıldı; canlı uygulama planı portal/sefer sırasını çözdü.

Ara durum: Vnum/aktif ilan araması DB core async ve CG/GC üzerinden çalışır;
satın almada süre yeniden kontrol edilir. Kendi pazar bilgisi DB core tek sorgu ve
CG/GC snapshot'a taşındı. Purchase/withdraw/deposit/close
mutasyon ve protokol geçişi tamamlanmadı; aşağıdaki kabul kriterleri açık kalır.

7 Ekim bilgi akışı doğrulaması: MSVC game/db/istemci geçti; native CTest 4/4,
gerçek UI metotları ve üretim DB parser/session gate testleri geçti. Snapshot
satır sınırı 256; taşan/bozuk cevap eski ekranı koruyacak DB hata durumu döner.
Kaynak `832a307c` için Linux game/db ve MariaDB migration + üretim info SQL
assertions geçti: [CI 37618421759](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37618421759).
Canlı oyun/flag kapalı tam derleme ve mutasyon crash güvenliği henüz doğrulanmadı.
Sonraki mutasyon geçişinin engine, item kimliği ve cache önkoşulları
[transaction sözleşmesinde](../OFFLINE_SHOP_TRANSACTION_CONTRACT.md) kayıtlıdır.
Transaction worker temel sınıfı `ENABLE_OFFLINE_SHOP_TRANSACTIONS` altında eklendi
(varsayılan kapalı, canlı purchase/withdraw bağlantısı yok). Yerel native testler
6/6, MSVC game/db flag açık/kapalı ve gerçek MariaDB worker fixture testi geçti;
journal runtime/schema gate/cache fence ve gerçek mutasyon geçişi bekliyor.
006 journal/escrow/delivery ve revision şeması eklendi; runtime kullanımı henüz
yoktur. [Bakım ve etkinleştirme kapısı](../OFFLINE_SHOP_V2_SCHEMA_DEPLOYMENT.md).
MariaDB baseline + 001–006, schema/revision/legacy/tekillik testleri ve gerçek
worker regresyonları [CI 37658225776](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37658225776)
üzerinde geçti (`d2bbaa12`); Linux game+db derlemesi de geçti.

**İş:** Offline shop mutasyonlarını DB core/async'a taşı; vnum indeksi/arama ve süre dolumu akışlarını tamamla; CG/GC geçişini planla.

**Kabul kriterleri:**

- [ ] Ana game thread'inde ağır SQL yoktur; purchase/withdraw/expire tek kazananlıdır; etkilenen satır kontrolü ve failure compensation vardır; 7 efsun korunur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] İki alıcıyla aynı item'i aynı anda satın al; satın alma ile süre dolumunu yarıştır; DB hatası, relog, kanal geçişi ve dolu envanter dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 1-C Battle pass v2

**İş:** Battle pass görev/progress/ödül akışını v2'ye taşı; dungeon ve diğer TriggerProgress hook'larını tamamla; chat command yerine CG/GC kullan.

**Kabul kriterleri:**

- [ ] İlerleme doğru olayda bir kez artar; ödül tekrarlanamaz; geçersiz paket ve eski istemci güvenli reddedilir; kayıt yükleme korunur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Mob/metin/boss/zindan görevlerini dene; aynı ödül paketini tekrar gönder; relog ve kanal değişimi sonrası sayaçları karşılaştır.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 1-D Level 300 tip ve stat düzeltmeleri

**İş:** Mob level alanlarını uint16 yap; TMobTable/proto/paket/client uyumunu sağla; PERCENT_LVDELTA sınırını ve stat puan kuralını düzelt. Mob element alanını Faz 10 ihtiyacıyla birlikte değerlendir.

**Kabul kriterleri:**

- [ ] 255, 256 ve 300 seviyeleri doğru okunur; delta negatif veya kontrolsüz katsayı üretmez; stat puanları hedef kuraldadır; DB ve paket boyutları eşleşir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] 255/256/300 mob ve karakterle EXP/hasar/stat dene; eski protoları yükle; max/min level farkını test et.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 1-E Switchbot ve Alternative Arts

**İş:** Switchbot için ortak TryChangeAttribute kuralları, maliyet/antiflag kontrolleri ve sadece aktif oyuncu pulse seti kur; Alternative Arts ayarlarını sınırla.

**Kabul kriterleri:**

- [ ] Item başına tek geçerli reroll oluşur; maliyet her başarılı işlemde bir kez tüketilir; yasak item değişmez; flag kapalı davranış çalışır.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Mühür/kostüm/equipped/exchanging item ve sıfır sarf ile dene; hızlı aç/kapat, relog, kanal değişimi ve invalid slot paketi gönder.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 1-LFS Binary dağıtımı

**İş:** Metin2.exe ve gerekli *.lib/PDF LFS politikasını belirle; .gitattributes güncelle; geçmişi yeniden yazma. FAZ 0 PDF'si normal Git olarak gönderildi.

**Kabul kriterleri:**

- [ ] GitHub boyut sınırı aşılmaz; LFS nesneleri remote'dadır; yeni clone client bağımlılıklarını alır; Linux CI LFS indirmeden game/db derler.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Temiz clone'da git lfs pull yap ve binary boyut/hash kontrolü yap; Linux server-only checkout ile build dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)

## L1 ek kabul — PLAYER_SAVE oturum koruması

- [x] Başarılı cache/SQL load sonrası eski peer/descriptor save'i cache'e yazılmaz;
  mevcut hesap peer'i doğrulanır. ENABLE_PLAYER_SAVE_SESSION_GUARD açık/kapalı
  native testleri ve MSVC game/db derlemeleri geçer (9/9 toplam CTest).
- [ ] Kalıcı revision/epoch, DB reconnect session handshake ve item cache/flush
  fence tamamlanır; bağı olmayan legacy save yolu kalıcı ekonomi güvencesi sayılmaz.

**Elle test listesi:**

- [ ] Aynı karakterde relog ve kanal geçişi; eski bağlantı save'i sonrasında Yang,
  konum ve progression yeni oturumu korur; geçerli final logout save'i kaybolmaz.
- [ ] DB restart/reconnect; çalışan oyuncuların meşru save'i korunur, yeni load
  sonrası koruma yeniden kurulur; syserr'deki retler beklenen olaylarla eşleşir.
- [ ] Game peer kapanışı/yeniden açılışı; farklı peer'de yeniden yüklenen karakterin
  bağı eski peer kapanışıyla silinmez; flag kapalı davranış ayrıca denenir.

## L0 gerçek oyun kabul turu — yeni öncelik

İlk FAZ 1 runtime teslimi 47 dosya + hash/yedek ile yapılmıştır; kullanıcı giriş
ekranını doğruladı. Fazın tamamı kabul edilmiş değildir.

- [ ] Karakter login, harita/farm, item/Yang, relog/kanal ve restart gerçek oyunda.
- [ ] CH1'de 360/361 map izin/config ve gerçek giriş kontrolü; map varlığı tek başına
  teslim değildir. Core syserr'deki 32–39 saniye lag ölçülüp nedeni çözülür.
- [ ] PvE kapsamı sunucuda uygulanır: PC→PC hasar/düello/lonca savaş yolları kapalı,
  PC→mob ve parti yardım becerileri çalışır; UI prototipleri/GM test girişleri
  normal oyuncuya çalışan sistem olarak sunulmaz.
- [ ] Sonrasında L1 kalıcı revision/reconnect/item cache fence ve L2 mutasyon
  bağlantısı sürer; ilk runtime teslimi bu işler bitene kadar ertelenmez.



## L0 PvE teslim kanıtı — 7 Ekim

- [x] ENABLE_PVE_ONLY server/client politikası ve UI guard; flag ON/OFF MSVC,
  native CTest 11/11 ve üretim UI metodu 4/4 geçti; C++ CI e43cd743 başarılı.
- [x] Desktop'a 18 dosya SHA/yedek ile dağıtıldı; normal kanal 1–4 config'lerinde
  360/361 MAP_ALLOW; core yeniden açılışı ve boşta readiness 90/90 doğrulandı.
- [x] Gerçek ekranda karakterin CH1 haritasına yüklenmesi görüldü.
- [ ] Hareket/envanter/combat, PC→PC reddi ve PC→mob/parti becerileri gerçek oyunda.
- [ ] Map 360/361 gerçek giriş/farm/clear ve yük altında lag nedeni doğrulaması.
- [x] Log integer düzeltmesi sonrası gerçek GM login satırı is_gm=1 doğrulandı.
- [ ] Normal logout/playtime ve oyunculu syserr kabul turu.
- [ ] Item/Yang, relog/kanal/DB reconnect/restart persistence; prototype/GM UI
  ve modern UI entegrasyonu ayrı kabul edilir; Claude review bekler.

Önceki L0 birleşik kutuları bütün senaryolar bitene kadar açık kalır.

- [x] İstemci asInvoker EXE derlendi, manifest/SHA/yedek ve yerel açılış doğrulandı.
- [ ] Computer Use input hatası çözülür; screenshot okumak kontrol testi değildir.


## 1-E ilk Arts adımı — 8 Ekim

- [x] Flicker yenilenme saati oyuncu başına; native gerçek heartbeat ile iki
  oyuncu, süre sınırı, saat taşması ve lifecycle testi; CTest 12/12 + MSVC game/db.
- [ ] İki gerçek Ninja aynı anda şarj tüketir/yeniler; tam şarj, bekleme, ölüm,
  relog/kanal turu ve syserr sonuçları. Başlangıç şarjıyla relog bypass ayrıca ele alınır.
- [ ] Typed HUD/VFX, beceri doğrulaması, hasar/timer tavanları ve aktif Arts
  pulse seti. Bu alt düzeltme 1-E veya FAZ 1 tamamlandı anlamına gelmez.


## 1-E Arts ikinci adım — hasar ve Momentum

- [x] Arts katsayıları 64-bit ara hesap/int tavanı; Flicker Momentum bonusu tek
  OnAttackHit yolunda. Gerçek fonksiyon adapter testleri ve MSVC game/db geçti.
- [x] Saat taşması/deadline=0/tam bitiş ve HUD kalan süre aynı yedi saniye kuralında.
- [ ] Gerçek Ninja skill/şarj/Momentum/hasar turu; yedi saniye sonra bonus ve affect
  biter, HUD eşleşir; farklı HP/direnç/critical ve yüksek progression ölçülür.
- [ ] UseSkill SP/cooldown/öğrenilmiş beceri/sınıf-group ve hareket/hedef doğrulama
  sırası; genel Damage ara hesap sınırları, typed HUD/VFX ve aktif pulse seti.


## 1-E Arts üçüncü adım — beceri kabul sırası

- [x] Arts normal sınıf-group/seviye/durum/maliyet/cooldown kapılarından sonra;
  hedef/map/saldırılabilirlik/mesafe/şarj ve hareket edilebilir Flicker inişi.
- [x] Cooldown reddi SP/HP kesmez; geçersiz formüller int dönüşümünden önce ret;
  başarısız Show şarj geri verir; Kasırga kapatma ücretsizdir.
- [x] Üretim fonksiyon adapter'ı flag ON/OFF, CTest 14/14 ve MSVC game/db.
- [ ] Gerçek karakterde SP/HP/cooldown, skill group, şarjsız/uzak/duvar arkasına
  ışınlanma retleri; Kasırga aç/kapa, bütün sınıfların hedefli Arts turu ve syserr.
- [ ] Genel cooldown saat taşması, relog şarj bypass, aktif pulse seti,
  typed HUD/VFX ve genel Damage sınırları; Claude review. 1-E tamamlanmadı.


Ek kabul koruması: Flicker/Kasırga replacement cast'in legacy hit bütçesi sıfır;
CheckSkillHitCount ek normal saldırı paketini reddeder. Addon Arts normal hit
bütçesini korur. Gerçek CheckSkillHitCount/HitOnce ON/OFF adapter testi dahil
CTest 14/14 geçti; SP/cooldown kaydı ikinci normal hasara izin vermez.
