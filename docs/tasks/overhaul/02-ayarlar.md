# Revizyon 02 — Ayarlar

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 01 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

DX9 WM_SIZING/WM_SIZE, üç pencere modu, çoklu monitör, çözünürlük ve konum; ölçek; arama/profil/uygula/iptal; kısayol/gamepad; yeniden bağlanma ve kanal değişimi.

## Kabul kriterleri

- [ ] UI %100/125/150 hit-test, kırpma ve tooltip testleri geçmeden açılmaz.
- [ ] Device reset kaynakları güvenlidir; iptal önceki ayarı geri yükler.
- [ ] Yeniden bağlantıda sahiplik, oturum ve zindan/ödül tekrarı sunucuda korunur.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

K16/K19 ayarları ilgili grafik dilimi gelene kadar hazır özellik olarak gösterilmez.
Grafik PR'ında şu kabul kriterleri ayrıca doğrulanır:

- [ ] Kısa/tam sayı, boyut/yalnız kritik/gizle; hit-stop kapatma, kamera kapatma/şiddet.
- [ ] Diğer oyuncu efektleri Tam/Sade/Kapalı; boss telegraph'ı hiçbir modda kapatılamaz.
- [ ] K17 otomatik aşama geçişi ayarı ve parti bekle davranışı; relog/iptalde tutarlı.

- [ ] Kenar sürükleme, minimize, alt-tab, monitör çıkarma ve üç mod/ölçek kombinasyonu.
- [ ] Bağlantı kes/relog: zindan ve ödül bir kez; ayar iptali ve kısayol çakışması.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 2 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.

## İlk dilim — pencere güvenliği (12 Ekim)

#24 sonrası güncel main üzerinde `ENABLE_WINDOW_RESIZE` (varsayılan OFF).
Sürükleme/minimize mesajları doğrudan D3D çağırmaz; son geçerli client boyutu
ana döngüye alınır. Yeni boyut ResetEx ile uygulanamazsa önceki sunum ayarları
geri yüklenir; bu da başarısızsa çizim/kaynak çağrılarından önce istemci durur.
Başarılı reset input parametrelerini sıfırlasa da onaylı ayarlar korunur.

- [x] Native testte tüm reset sonuçları, input mutasyonu ve 1000 boyut isteği.
- [x] Gerçek uygulama fonksiyonları: minimize/sürükleme bekleme, client rect
  eksenleri, UI boyutu, geri alma, tekrar giriş koruması ve Win32 hata yolları.
- [ ] Gerçek istemcide harita/HUD/gölge, minimize/alt-tab, sürükleme ve maximize.
- [ ] Gerçek cihaz kaybında geri alma ve çıkış; farklı monitör/DPI.

İlk dilim tüm Ayarlar fazının tamamlandığı anlamına gelmez. Üç pencere modu,
monitör/konum, 15 saniye kullanıcı onayı/İptal, %125/%150 ölçek, arama/varsayılan,
kısayol/gamepad ve güvenli reconnect/kanal değişimi sonraki dilimlerdir.
Canlı kabul tamamlanana kadar flag varsayılan OFF ve yerel dağıtım yapılmaz.
Kaynak ve test ayrıntıları: [WINDOW_RESIZE_SAFETY.md](../../reference/WINDOW_RESIZE_SAFETY.md).

## İkinci dilim — ekran modu, monitör ve konum

#25 merge sonrası doğrudan main tabanlı `codex/overhaul-02-display-modes`.
`ENABLE_WINDOW_RESIZE` OFF kalır. Pencereli/kenarlıksız geçiş, monitör seçimi,
ortala/mevcut konum ve tekrar konum kaydetme aynı 15 saniyelik onaya bağlıdır.
İlk Uygula değişikliği dener, ikinci Uygula kaydeder. ESC/kapatma/seçim değişimi,
süre aşımı ve atomik config kayıt hatası önceki boyut/stil/yerleşimi geri alır.
Monitör aygıt adı kalıcıdır; çıkarılan monitör için birincil ekrana dönüş vardır.
WM_DISPLAYCHANGE işlemi ve geri dönüş ana döngüde yürütülür.

Eski tam ekran yolu korunur: yalnız birincil monitör, yeniden başlatma gerektirir.
Tam ekrandan başka moda geçiş de yeniden başlatma gerektirir. Bu dilim gerçek
exclusive fullscreen/adapter değiştirme veya tüm üç modda canlı geçiş teslimi değildir.

- [x] Üretim native fonksiyonlarında hidden Win32 pencere ile canlı geçiş, tam
  yerleşim geri dönüşü, kayıt hatası, geç onay, reset hata yolları ve fatal durdurma.
- [x] Sentetik negatif ekran koordinatları, eski monitör adı ve ekran dışı konum.
- [x] Gerçek config round-trip, eski WINDOWED uyumu ve atomik kayıt hatası.
- [x] Üretim Python işleyicilerinde iki tıklama onayı, süre, ESC, kayıt hatası,
  seçim değişimi, yeniden başlatma etiketi ve flag kapalı sahne ayarları.
- [ ] Gerçek oyun: iki monitör arasında taşı, negatif origin ve görev çubuğu.
- [ ] Önizlemede monitörü çıkar; pencerenin erişilebilir kalmasını doğrula.
- [ ] Harita/HUD/tooltip, maximize/restore, alt-tab, minimize, %100/125/150 DPI.
- [ ] Yeniden başlatınca seçilen ekran/stil/konum ve eski WINDOWED config uyumu.
- [ ] Gerçek exclusive fullscreen ve adapter değişimi için ayrı kabul/review.

Ayarlar fazı tamamlanmadı. Ölçek, arama/varsayılan, kısayol/gamepad ve güvenli
reconnect/kanal değişimi açık. Ardından Envanter → Mühür Kasası → Mühür motoru.

## Üçüncü dilim — ölçek, arama ve yeniden bağlantı

#26 merge sonrası güncel main tabanlı `codex/overhaul-02-settings-completion`.
İstenen üç başlık aynı Ayarlar fazında uygulanır. Ölçek yeniden başlatmada;
arama/sonuçtan sekmeye geçiş ve varsayılan görünüm mevcut modern menüde.
Reconnect yeni auth, iki güncel PID kontrolü ve aynı game çekirdeğine dönüş
kullanır. Sunucuda 90 saniye hesap/PID/instance kaydı vardır; reward replay yoktur.
Kaynak ayrıntıları: [SETTINGS_SCALE_RECONNECT.md](../../reference/SETTINGS_SCALE_RECONNECT.md).

- [x] Üretim koordinat/fare/scissor ve GAME/UI çizim ayrımı, ON/OFF native test.
- [x] Config round-trip; kayıt hatasında ölçek/reconnect tercihi geri alma.
- [x] Türkçe arama ve kapalı özellikleri sonuçlardan çıkarma.
- [x] Retry sınırı, yinelenen failure, eski/eksik/çift PID ve ikinci tablo yarışı.
- [x] Sunucu TTL, hesap sahipliği, kayıt tüketimi, map tekrar kullanımı, kayıt sınırı.
- [x] Native üretim yolları: town warp, ExitToSavedLocation, çapraz map/forced kat
  geçişi, aynı-map Show, köyde dirilme (recall/fallback), karakter seçimi/logout/quit.
  Gerçek kopuş kayıt oluşturur; bu kasıtlı çıkışlar oluşturmaz. Başarısız warp,
  tamamlanmamış çıkış sayacı ve yükleme tekrarında özgün TTL ayrıca kontrol edilir.
- [ ] Gerçek oyun: zindan → köy ve ExitToSavedLocation sonrası hedefte kal;
  d.jump_all/d.new_jump_all ile kat değiştir; ölünce köyde diril; karakter seçimine
  dön. Bu yolların hiçbirinde eski zindana geri çekilme/90 sn yeni tutma olmasın.
- [ ] Gerçek oyunda %100/125/150: tüm HUD, envanter drag/drop, tooltip,
  metin ve düğme hit-test, kırpılan kaydırma listeleri; küçük pencereye dönüş.
- [ ] Kopma/İptal/auth reddi/başka yerde giriş; hiçbir geç callback oyuna sokamaz.
- [ ] Solo ve parti zindanında 90 sn içinde dön; aşama/üye/cooldown tutarlı olsun.
- [ ] 90 sn aşımı, instance destroy/reuse ve restart güvenli çıkışa dönsün.
- [ ] Boss bitişi/ödül anında kop; item/yang/ödül tam bir kez, syserr temiz olsun.
- [ ] Boss ölü/instance tamamlandı/çıkış sayacı sürüyor: tekrar bağlanınca sandık,
  d.give ve completion flag ödülü yeniden verilmesin; mevcut sayaç/aşama korunsun.
- [ ] Claude kritik review ve yerel `_start_server.bat` açılış testi.

`ENABLE_UI_SCALE` ve `ENABLE_AUTO_RECONNECT` varsayılan OFF kalır. Canlı kabul
çalıştırılmış sayılmaz. Faz 2 tamamlanmadı: çözünürlük listesi, kısayol/gamepad,
kanal değişimi ve faz sonu kabul/review kapanmadan Envanter'e geçilmez.

## Dördüncü dilim — çözünürlük, kontroller ve kanal

#27 merge sonrası güncel main üzerinde `codex/overhaul-02-input-channels`.
Kaynak: [SETTINGS_INPUT_CHANNELS.md](../../reference/SETTINGS_INPUT_CHANNELS.md).
Yeni `ENABLE_INPUT_CUSTOMIZATION` ve `ENABLE_CHANNEL_CHANGE` varsayılan OFF;
kanal ON için iki uçta reconnect ON gerekir. Migration yok.

- [x] Monitör/moda bağlı boyut listesi, native boyut doğrulaması ve mevcut 15 sn
  onay/geri alma; kenarlıksız doğal boyut, tam ekran yeniden başlatma.
- [x] Altı mevcut UI kısayolu, ayrılmış tuşlar, açık çakışma takası, atomik kayıt.
- [x] Opt-in XInput hareket/saldırı/toplama/hızlı yuva/menu; focus/modal/unplug
  bırakma ve nötr bekleme. Sağ kol, titreşim ve tüm UI navigasyonu kapsam dışı.
- [x] Tipli kanal isteği/cevabı, sunucu izinleri, açık quest/işlem/warp retleri,
  P2P hedef, input freeze; taze auth + aynı PID + hedef map-core.
- [x] 19 CTest grubu: üretim native/Python testleri, bağımsız kanal/ekran flagleri;
  controller/network taşıması
  stub'dır. Bu işaret gerçek oyun testi veya faz sonu review kabulü değildir.
- [ ] Tam MSVC istemci/sunucu ON/OFF ve Linux/MariaDB CI sonucu PR'da.
- [ ] Gerçek istemci: her monitörde pencereli çözünürlük seç, onayla/iptal et,
  monitörü çıkar; eski serbest boyut/konum geri gelsin. Fullscreen restart test et.
- [ ] Gerçek UI: kısayol değiştir/takas et/kaydet/restart; ESC eski ayarı korusun;
  IME/chat ve mevcut hareket/kamera/hızlı yuva tuşları çalışsın.
- [ ] Gerçek XInput cihazı: nötr başlat, 60 FPS tek basış tek menü; klavye ile
  birlikte tut/bırak; alt-tab, modal quest, ayarlar ve cihaz çıkarma takılı eylem
  bırakmasın. Cihaz tekrar takılınca nötr olmadan hareket/saldırı başlamasın.
- [ ] Gerçek iki kanal/auth/DB: kabul/ret/offline, güncel karakter slotu/map-core,
  timeout/iptal/başka yerde login; kanal adı başarılı girişte değişsin.
- [ ] Zindan/parti/savaş/takas/pazar/depo/quest/cube/refine/warp sırasında ret;
  onay beklerken spam item/yang paketleri işlenmesin. DB gecikmesi/peer kaybı ve
  kanal düşmesi güvenli sonuçlansın; item/yang/ödül sayısı değişmesin.
- [ ] `_start_server.bat`, syserr ve #27'den kalan bitmiş zindan/sandık/d.give
  ödül testi; ardından Claude kritik faz sonu review'ı ve merge.

Kod dilimleri hazır olduğunda teslim “Faz 2 tamam, Claude faz sonu review'ı
bekliyor” diye belirtilir; yukarıdaki canlı kabul ve review kapanmadan flagler
açılmaz. Sonraki sıra Envanter → Mühür Kasası → Mühür motoru.
