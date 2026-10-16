# U04 — Unity teknik dilimi

Son yerel review: Claude `5893ad23` için engel olmadığını bildirdi. Ardından
fixture'ın geliştirme DB'sini kirletmesi notu için ayrı 3307 test instance'ı,
ayarlanabilir SQL/oyun portları ve DB kimlik kontrolü eklendi. 23/24 hesaplarının
temizliği planlandı; silinmedi. [Ayrım ve temizlik planı](../reference/U04_TEST_ISOLATION_2026-10-16.md).
16 Ekim devamı: gerçek Windows player'da mühür tak/çıkar/yeniden tak, Tempo
hasarı, iki istemcili loot sahipliği ve iki relog dar kabulü geçti. SQL cache
flush sonrasında kalıcılık da ayrıca kontrol edildi.
[Kanıt ve kapsam](../reference/U04_SEAL_LOOT_RELOG_2026-10-16.md).
Yeni teslim Claude yerel review bekliyor; Actions kullanılmıyor.
`a831204d` review'ı socket dinleme/ilan karışıklığı nedeniyle engellendi.
Takip düzeltmesi ayrı `BIND_IP` ve `PUBLIC_IP`, varsayılan wildcard dinleme ve
normal CONFIG ile localhost PC girişini kapsar:
[düzeltme kanıtı](../reference/U04_BIND_ADDRESS_REVIEW_FIX_2026-10-16.md).

Durum: PC giriş/seçim/hareket/durma/savaş/mühür/loot/relog dar yerel kabulü geçti;
gerçek içerik, etkileşim/VFX, yarış varyantları ve Android/WebGL kabulü açık.
U04 tamamlanmadı.
Branch: codex/u04-unity-teknik-dilim. Kaynak: docs/UNITY_PVE_PLAN.md.

## Uygulama ve kabul kapıları

Protokol struct'ları, ağ arayüzü ve oyun veri modeli mevcut. .NET testinin geçmesi Unity Editor/PC/Android/WebGL build veya gerçek oyun kabulü değildir.

Claude review: https://github.com/CeyhunOzcorapsiz/M2DEV/pull/82#issuecomment-6194049169

- [x] Mevcut sunucunun libsodium key exchange/challenge/token/stream kodu Unity native plugin'ine bağlandı.
- [x] Gerçek C++ SecureCipher ile parçalı/birleşik bayt ve token reddi çapraz testleri.
- [x] Auth → login key → ayrı şifreli game bağlantısı; varsayılan 11000/11011, yerel fixture testleri.
- [x] Geçit saf bayt köprüsü; TLS'siz yalnız 127.0.0.1; IP/byte limitleri.
- [x] CG/GC header sabitleri üretim tanımlarıyla eşleşiyor; CI çapraz kontrolü eklendi.
- [x] Unity Editor import ve PC build (6000.0.85f1, 16 Ekim yerel kayıt).
- [x] Programmatik PC tanı sahnesinde gerçek sunucu: giriş → hareket → savaş → mühür → loot → iki relog, sonrasında SQL kalıcılık kontrolü.
- [ ] Gerçek oyun içeriği/UI/animasyon ve elle PC kullanım kabulü; eş zamanlı loot yarışı varyantları.
- [ ] Gerçek Android cihaz akışı ve WebGL bağlantısı.

Tamamlanmamış kapılar faz tamamlandı olarak raporlanmaz. Sunucuya şifresiz istemci istisnası eklenmez.

## Yerel doğrulama ve dağıtım

Native plugin MSVC ile vendored libsodium ve gerçek `game/SecureCipher.cpp` kullanılarak derlendi.
`rokin2-unity/Native~/README.md` plugin build/yerleşimi ve test komutlarını açıklar.
Unity C# kütüphanesi .NET Standard 2.1 hedefinde de derlenir; bu Unity Editor build'i değildir.
WebGL transport JS köprüsü eklendi; native static-link ve gerçek browser build'i açık kabul kapısıdır.
Test fixture export'ları normal plugin build'inde kapalıdır.

## U04 oturum dilimi — giriş, seçim ve güvenli relog

Branch: `codex/u04-session-lifecycle`. Güncel main tabanlı bağımsız dilim;
U04'ün bütün oynanabilirlik kabulü tamamlanmış değildir.

Önceki akışta auth taşıyıcısı oyun bağlantısına geçerken dispose ediliyor,
ikinci `ConnectAsync` ise mevcut oyun taşıyıcısını auth gibi kullanıyordu.
Bu, TCP'de sonraki auth → game geçişinde dispose edilmiş istemciyi
yeniden kullanabiliyor; WebSocket'te de yanlış taşıyıcı/oturum durumuna yol açıyordu.

- [x] Auth taşıyıcısı bağlantılar arasında yeniden kullanılabilir; her auth/game
  fiziksel bağlantısı kendi yeni şifreleme el sıkışmasını yapar. Her game geçişi
  yeni taşıyıcı kullanır; relog yeni auth girişi gerektirir, şifre saklanmaz.
- [x] Emekli bağlantının önceden kuyruğa alınmış connected/packet/EOF callback'i
  veya geç tamamlanan connect hatası yeni oturumu değiştiremez.
- [x] Game login reddi yeni auth gerektirir; oyun sunucusuna Login3/şifre yollanmaz.
- [x] Boş karakter yuvası seçilemez; EnterGame yalnız LOADING sonrasında ve bir kez;
  InGame yalnız EnterGame yollandıktan sonra gelen GAME fazıyla açılır.
- [x] GameEngine'in hareket, saldırı ve envanter/mühür istekleri InGame öncesinde
  ve kopmadan sonra gönderilmez; eski mutasyonlar yeniden oynatılmaz.
- [x] Kopmada karakter listesi, seçim, entity, envanter, savaş ve zindan HUD verileri
  temizlenir. Engine sahibi kapanışta `Dispose()` çağırır; auth/game taşıyıcıları
  kapanır. Unity tarafındaki çağrılar ana thread'den yapılır; ağ callback'leri
  bağlantı başlatılırken yakalanan Unity synchronization context'ine teslim edilir.
- [x] .NET: 77 test geçti (0 atlanan); gerçek üretim C++ SecureCipher peer'i ve
  loopback TCP ile auth → Login2 → karakter seçimi → LOADING → EnterGame → GAME
  → relog akışı art arda iki kez geçti. Bu peer, çalışan game/db sunucusu değildir.
- [x] .NET Standard 2.1 derlemesi: 0 uyarı, 0 hata.

CG/GC şeması/header, sunucu kodu, migration ve feature flag sözleşmesi değişmedi;
bu mevcut istemci oturumunun hata düzeltmesidir. Yeni oyun sistemi eklenmedi.
Linux CI mevcut Unity native/protokol job'ında bu testleri de çalıştırır.

### Çalıştırılmamış elle testler / kabul kapıları

- [ ] Unity Editor import + PC build; gerçek game/db ile normal giriş ve iki relog.
- [ ] Yanlış şifre, game bağlantısı reddi ve giriş/yükleme sırasında iptal/kopma;
  eski karakter, eşya veya zindan ekranının yeni hesaba taşınmaması.
- [ ] PC hareket → savaş → mühür → loot → relog ve kalıcı veri karşılaştırması.
- [ ] Gerçek Android ve WebGL build/cihaz bağlantısı. Bu ortamda Unity Editor yok;
  .NET/TCP testi Editor, render, mobil veya tarayıcı kabulü sayılmaz.
- [ ] Kanal 99/kanal değişimi ve güvenli gerçek IP aktarımı:
  [web yayını kapıları](UNITY_WEB_RELEASE_GATES.md) hâlâ açık; genel web yayını kapalıdır.

Oturum dilimi [#90 Claude review](https://github.com/CeyhunOzcorapsiz/M2DEV/pull/90#issuecomment-6202037796)
ile `ae166e4d` üzerinde onaylandı ve main'e merge edildi (`247ca9ab`). U04 faz sonu
review'ı ve yukarıdaki oyun içi kabul tamamlanmadan U05'e geçilmez.

## U04 dünya dilimi — karakter, hareket, ölüm ve ganimet

Branch: `codex/u04-world-state`; taban güncel main (`247ca9ab`).
Durum: #91 Claude onayıyla main'e merge edildi; oyun içi kabul bekliyor.

### Teslim ve kabul kriterleri

- [x] `MAIN_CHARACTER` paketi tam 118 byte olarak okunur; VID yanında isim, race,
  koordinat, empire ve skill group gerçek yerel entity'ye bağlanır. Testte elle
  `SetLocalPlayer` çağrısı gerekmez. Sonraki add/info paketleri aynı nesneyi günceller.
- [x] Entity türleri üretim `ECharType` ile aynı: monster=0, stone=2, player=6,
  horse=8. Yanlış player=0 / monster=2 / pet=4 eşlemesi kaldırıldı. Hasar maskesinde
  normal/poison/dodge/block/penetrate/critical bitleri üretim `char_battle.cpp` ile
  çapraz kontrol edilir; normal vuruş kritik vuruş sanılmaz.
- [x] Sunucunun MOVE hedefi, dönüşü (`rot * 5`), zamanı ve süresi işlenir.
  Sunucu koordinatı ile `SamplePosition(serverTime)` görsel örneklemesi ayrıdır;
  uint32 saat sarımı ve int32 koordinat farkları taşmadan test edilir. Yeni move
  önceki hareketin o andaki örneğinden başlar; istemci hareket isteği sunucu
  snapshot'ını değiştirmez. Gerçek renderer ve sunucu saat eşitlemesi bu teslim değildir.
- [x] Değişken uzunluklu SYNC_POSITION bütün satır sınırları kontrol edildikten
  sonra uygulanır; bozuk kuyrukla kısmi güncelleme yoktur. Bilinmeyen VID, hareket
  veya sahiplik paketinden hayali entity/eşya üretemez.
- [x] DEAD ve add-state ölüm bitleri dünyaya uygulanır; yeniden add canlanmayı
  günceller. Add/update ayrı olaylardır; yinelenen add ikinci model spawn ettirmez.
  Despawn ve oturum temizliği görsel tüketicilere kaldırma olaylarını gönderir.
- [x] Ground add/ownership/delete paketleri konum, vnum ve sahip etiketini taşır.
  Protokolde bulunmayan stack count/efsun uydurulmaz. Pickup yalnız aktif InGame
  oturumunda, görünen VID için tipli CG paketi gönderir; yerden silme veya envantere
  ekleme ancak GC cevaplarıyla olur. Gerçek sahiplik/mesafe/parti/kapasite kararı sunucudadır.
- [x] Dünya paketlerinde tam boyut kontrolü; eksik/fazla byte bağlantıyı kapatır.
  Auth aşamasındaki dünya paketleri, kopmadan sonra eski paketler ve pickup reddedilir.
- [x] Üretim C++ struct/enum'larıyla üretilen test paketleri C# tarafında okunur.
  Gerçek C++ SecureCipher ve loopback TCP testi iki kez auth → seçim → dünya/hareket
  → pickup → sunucunun envanter cevabı → relog akışını doğrular. Bu bir game/db testi değildir.
- [x] Yerel 107 .NET testi, 2 C++/header CTest kontrolü ve .NET Standard 2.1 derlemesi geçti.

### Uyumluluk ve dağıtım

Sunucu kaynakları, CG/GC wire şemaları, drop/maliyet/DB kuralları ve migration'lar
değişmedi. Mevcut paketlerin Unity tüketicisi tamamlandı; yeni mekanik/ENABLE flag
yoktur. Test export'u yalnız `ROKIN2_CRYPTO_TEST_FIXTURE=ON` ile derlenir;
dağıtım plugin'i OFF kullanır. CI'da yeni job yok; mevcut Linux Unity job'ının
test derlemesine üretim header'ları eklendi. MSVC istemci CI'a eklenmedi.

### Çalıştırılmamış elle testler ve sonraki U04 sırası

- [x] Unity çalışma sahnesi/başlatıcı ve entity/ganimet görsel nesneleri bağlandı;
  Unity'nin kendi geçici geometrileriyle Editor/PC açılışı yapıldı. Gerçek oyun
  modeli/terrain aktarımı henüz tamamlanmadı.
- [ ] Sunucu saati/prediction düzeltmesi ve hareket görüntüsünü gerçek sahnede doğrula.
- [ ] Mühür GC sonuçları, slot snapshot'ı ve savaş etkisini gerçek istemci akışına bağla.
- [ ] Gerçek game/db ile mob/taş türü, ölüm/canlanma, yerden item toplama, sahiplik,
  dolu envanter, iki oyuncunun aynı loot isteği, relog ve kalıcılık testi.
- [ ] PC'de kısa zindan → mühür etkisi → loot → relog kabulü; gerçek Android cihazı.
- [ ] WebGL build ve [IP/kanal kabul kapıları](UNITY_WEB_RELEASE_GATES.md).

U04 dünya dilimi [#91 Claude review](https://github.com/CeyhunOzcorapsiz/M2DEV/pull/91#issuecomment-6202911737)
ile `5e2a0d7d` üzerinde onaylandı ve main'e merge edildi (`bff77266`). Bu kayıt
renderer, animasyon, gerçek server loot transaction'ı veya cihaz kabulünün geçtiği
anlamına gelmez; U04 bitmedi.

## U04 PC sahne dilimi — 16 Ekim 2026

Branch: `codex/u04-pc-scene`; taban main `bff77266`. Durum: sahne ve test araçları
kodlandı; Unity Editor ve lisans etkin. Yerel Editor, PlayMode ve Windows başlangıç
kontrolleri geçti; gerçek game/db oynanış kabulü açık. Son düzeltmeler yalnız yerelde.

16 Ekim son doğrulama: gerçek game/db ile PC giriş → karakter → hareket → durma →
normal PvE saldırısı geçti (hedef GC hasarı 85, ikinci engine'den MOVE/WAIT
doğrulaması). Tam U04 kabulü açık. Yeni quest paketleme ve TARGET bağlantısı
**[KRİTİK] Claude yerel review'ı bekler**. 118 .NET, 3 PlayMode, 2 CTest ve
4 kanıt denetimi testi geçti. Ayrıntı, build kimlikleri, ana klasör U10 dalı ve
çalıştırılmamış testler: [yerel kabul raporu](../reference/U04_LIVE_ACCEPTANCE_2026-10-16.md).
Kullanıcının son talimatı: Actions kotası dolu; yeni işler yalnız yerel commit ile
teslim edilir ve dal + SHA paylaşılır. GitHub CI tetiklenmez.

### Teslim ve kabul kriterleri

- [x] Feature flag `ENABLE_UNITY_TECHNICAL_SLICE`. Kapalıyken sahne ağ bağlantısı
  başlatmaz. Açıkken mevcut şifreli TCP engine'ine bağlanan yerel giriş/seçim paneli.
- [x] Entity/loot ekleme, güncelleme, ölüm ve kaldırma olaylarının sahne nesnelerine
  bağlantısı; yeniden bind/kopmada eski görseller ve event abonelikleri temizlenir.
- [x] Üretim PING (8 byte) ile uint32 sarımını koruyan, Unity timeScale'den bağımsız
  saat; MOVE zamanı da tahmini günceller. Bu RTT telafili saat senkronizasyonu değildir.
- [x] Büyük sunucu koordinatları float'a çevrilmeden önce yerel origin çıkarılır;
  100 sunucu birimi/metre, Y/Z eksen dönüşümü testlidir.
- [x] Gerçek sunucu LOADING → MAIN_CHARACTER sırası için EnterGame bekletilir;
  yapılandırılmış CLIENT_VERSION (70 byte) önce gönderilir. Bozuk/taşan sürüm
  reddedilir; sunucunun sürüm doğrulaması değiştirilmez.
- [x] Yerel tahmini WASD, yalnız mob/metin için saldırı ve GC onaylı loot akışı
  sahneye bağlandı. Kullanılan şekiller temsili Unity geometrileridir; harita,
  terrain, gerçek hareket hızı ve savaş animasyonu kabulü değildir.
- [x] Üretim DLL'sini doğrulayan Prepare/PlayMode/Build/Smoke/Launch aracı;
  URP varlık üretimi ve tekrarlanabilir PC build/test çıktı yolları.
- [x] 117 .NET testi (0 atlanan), .NET Standard 2.1 derlemesi (0 uyarı/hata),
  2 C++ wire/başlık testi geçti. Şifreli TCP fixture'ında sürüm → EnterGame sırası
  iki oturumda doğrulandı. Fixture çalışan game/db değildir.
- [x] Unity Hub ve 6000.0.85f1 Editor kuruldu. Kurulum dosyasının Authenticode
  imzası Unity Technologies SF / Valid doğrulandı; kurulumun tamamlandığı ekran
  görüldü. URP, Editor ile gelen 17.0.4 sürümüne eşlendi.
- [x] İlk gerçek import'ta test runner referanslarının iki kez eklenmesi düzeltildi.
  Kullanılmayan Cinemachine 3.1.2'nin HDRP asmref hatası nedeniyle bu bağımlılık
  kaldırıldı; mevcut kamera zaten standart Unity Camera kullanıyor.
- [x] Editor Prepare başarılı; 3/3 sentetik PlayMode testi geçti (0 atlanan).
- [x] Windows x64 Development build başarılı: 0 hata, 69 uyarı. Kanıt:
  `build/unity-pc/build-result.txt` ve `build.log`; uyarısız derleme diye raporlanmaz.
- [x] Gerçek Windows player/native crypto başlangıcı ve 1280×720 görüntü kontrolü.
  Gizli pencerede siyah görüntü üretilmesi yakalandı; smoke görünür pencerede çalışır
  ve tek renk/boş görüntüyü reddeder. Önceki siyah görüntü 1 örnek renk ile negatif
  kontrolde reddedildi. Son `scene-smoke.png` görsel olarak da incelendi.
  Bu kontrol game/db'ye bağlanmaz; gerçek oyun kabulü değildir.

### Çalıştırılmamış testler / sonraki adımlar

- [ ] Flag kapalı çalışma sahnesinde bağlantı açılmadığının ayrı canlı kontrolü.
  İlk flag kapalı Editor derlemesi ve sonraki açık PC build geçti; kapalı player
  çalıştırması henüz yapılmadı.
- [ ] Çalışan game/db ile doğru/yanlış şifre, karakter seçimi, iki relog,
  bağlantı kesilmesi ve eski entity/ganimetin temizlenmesi.
- [ ] Gerçek karakter/mob/metin hareket ve ölüm, loot sahipliği/dolu envanter/
  iki oyuncu yarışı; kalıcılık. Gerçek modeller, terrain ve animasyon entegrasyonu.
- [ ] Mühür GC sonuçları ve savaş etkisi, kısa zindan uçtan uca kabulü.
- [ ] Android cihazı ve WebGL/IP/kanal kabul kapıları.

Sunucu ve wire şemaları değişmedi; migration yok. .NET projesi yalnız
`Assets/Scripts/**/*.cs` derler; Unity runtime/editor test sonucu gibi raporlanmaz.
Unity/MSVC CI işi eklenmedi. Çalıştırma ve kanıt yolları:
[PC sahne rehberi](../../rokin2-unity/README.md).

Bu U04 alt teslimidir. U04 fazı tamamlanmadı; Claude dilim review'ı ve faz sonu
review beklenir. Kurulum dosyaları/önbellek ve özel imzalama anahtarı Git'e girmez.

### GitHub Actions durdurma — kullanıcı talimatı, 16 Ekim 2026

Kullanıcı 1.800/2.000 dakika (%90) kullanım uyarısı paylaştı ve ek ücret riskinden
kaçınmak için Codex'in GitHub Actions kullanmasını durdurdu. Mail anındaki sayı
güncel kota diye kabul edilmez. Fatura API erişimi yok; Chrome erişimi de verilmedi.
Hesapta 0 USD bütçe/hard stop ayarı doğrulanamadı ve değiştirilmedi.

Kullanıcı yeniden açıkça izin verene kadar **yeni PR, CI tetikleyen push, workflow
dispatch ve rerun yok**. Geliştirme, commit ve test yalnız yerelde ilerler. #92'nin
GitHub head'i `85694fca`; yukarıdaki gerçek Editor düzeltmeleri ve sonuçlar bu head'e
henüz gönderilmedi. Eski yeşil CI, bu yeni yerel değişikliklerin CI sonucu sayılmaz.
