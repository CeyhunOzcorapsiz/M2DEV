# U04 — Unity teknik dilimi

Durum: ağ katmanı review düzeltmesi uygulandı; oyun içinde doğrulanmadı.
Branch: codex/u04-unity-teknik-dilim. Kaynak: docs/UNITY_PVE_PLAN.md.

## Uygulama ve kabul kapıları

Protokol struct'ları, ağ arayüzü ve oyun veri modeli mevcut. .NET testinin geçmesi Unity Editor/PC/Android/WebGL build veya gerçek oyun kabulü değildir.

Claude review: https://github.com/CeyhunOzcorapsiz/M2DEV/pull/82#issuecomment-6194049169

- [x] Mevcut sunucunun libsodium key exchange/challenge/token/stream kodu Unity native plugin'ine bağlandı.
- [x] Gerçek C++ SecureCipher ile parçalı/birleşik bayt ve token reddi çapraz testleri.
- [x] Auth → login key → ayrı şifreli game bağlantısı; varsayılan 11000/11011, yerel fixture testleri.
- [x] Geçit saf bayt köprüsü; TLS'siz yalnız 127.0.0.1; IP/byte limitleri.
- [x] CG/GC header sabitleri üretim tanımlarıyla eşleşiyor; CI çapraz kontrolü eklendi.
- [ ] Unity Editor import ve PC build.
- [ ] PC giriş → hareket → savaş → mühür → loot → relog.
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

Oturum dilimi Claude review'ı bekler. U04 faz sonu review'ı ve yukarıdaki oyun içi
kabul tamamlanmadan U05'e veya geniş görsel uygulamaya geçilmez.
