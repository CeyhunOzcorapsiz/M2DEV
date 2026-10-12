# Ayarlar — çözünürlük, kontroller ve kanal geçişi

#27 sonrası doğrudan `origin/main` tabanı; Ayarlar'ın dördüncü dilimi.
Görev: [Revizyon 02](../tasks/overhaul/02-ayarlar.md). Canlı kabul henüz yapılmadı.

## Çözünürlük

`ENABLE_WINDOW_RESIZE` açıkken seçilen monitörün 32-bit sürücü modları ve
pencereli modda çalışma alanına **çerçevesiyle sığan** standart boyutlar listelenir.
Minimum 800×600; aynı boyut tek kez görünür. Kenarlıksız mod monitörün fiziksel
boyutunu kullanır. Tam ekran yalnız birincil monitörde sürücünün desteklediği
boyutları kabul eder; eski tam ekran geçişi yeniden başlatma gerektirir.
60 Hz varsa tercih edilir, yoksa desteklenen en düşük frekans seçilir.

Seçim ayar dosyasını değiştirmez. Uygula önizlemeyi başlatır; ikinci Uygula
15 saniye içinde onaylar. ESC/kapatma/süre aşımı/kayıt hatası geri alır.
Native katman monitör ve boyut çiftini tekrar doğrular; kısmi/geçersiz boyutu
reddeder. Monitör/mod değişince önceki açık çözünürlük tercihi temizlenir.
Serbest pencere sürükleme boyutu, listeden seçim yapılmadıysa zorla değiştirilmez.

## Kontroller

`ENABLE_INPUT_CUSTOMIZATION` varsayılan OFF. Kontroller düğmesinde mevcut altı
UI eylemi (envanter, harita, zindan rehberi, amblem, Arts görünümü, loot özeti)
sekiz güvenli tuşa atanabilir. Hareket/IME/modifier/kamera tuşları ayrılmıştır.
Çakışan tuş sessizce üzerine yazılmaz; açık Takas yap kararı gerekir.
Değişiklikler Uygula'ya kadar geçicidir; İptal ve ESC kayıtlı tercihleri yükler.
`controls.json` boyut/tip/benzersizlik kontrolü ve atomik değişimle kaydedilir;
bozuk veya büyük dosya varsayılanlara döner. Kayıt hatası eski dosyayı korur.

Gamepad opt-in ve varsayılan kapalıdır. Sistem dizininden XInput 1.4/9.1.0
yüklenir; dört porttan ilk bağlı cihaz kullanılır. Sol kol/yön tuşları hareket,
A saldırı, X toplama, LB/RB/B/Y ilk dört hızlı yuva, Start envanter, Back harita.
Eylemler mevcut oyun işleyicilerine gider; yeni ödül/ekonomi komutu yoktur.
Odak kaybı, modal pencere, ayarlar, web penceresi, cihaz çıkarma veya ayar
değişimi tutulan gamepad eylemlerini bırakır. Yeniden etkinleşme nötr duruş
gerektirir. Menü/hızlı yuva eylemleri yalnız düğmeye ilk basıldığında çalışır.
Gamepad bırakılması fiziksel klavyeyle hâlâ tutulan eylemi iptal etmez.
Sağ kol kamerası, titreşim ve bütün UI'da gamepad navigasyonu bu dilimde yoktur.
Bu teslim mevcut eylemlerle kullanılabilir başlangıç desteğidir.

## Sunucu onaylı kanal geçişi

`ENABLE_CHANNEL_CHANGE` iki uçta varsayılan OFF; ON derleme
`ENABLE_AUTO_RECONNECT=ON` gerektirir. Bağlantı sekmesi WINDOW_RESIZE kapalıyken
de kullanılabilir; ekran boyutlandırma flag'ine bağımlı değildir. Modern Bağlantı sekmesinde ayrı bir
Kanal değiştir eylemi vardır; genel ayarların Uygula işlemi kanalı değiştirmez.
Hedefler **login sırasında açıkça seçilen realm** ve aynı auth endpoint'ine
bağlanır; IP benzerliğinden sunucu tahmini yapılmaz. Realm bilgisi olmayan eski
otomatik login yapılandırmasında kanal seçimi gösterilmez/kullanılamaz.

| Paket | Header | Boyut | İçerik |
|---|---|---|---|
| CG CHANNEL_TRANSFER | `0x0310` | 9 | uint16 header/length, uint32 id, uint8 kanal |
| GC CHANNEL_TRANSFER | `0x0311` | 10 | Aynı alanlar + uint8 durum |

Ortak tanım `src/common/channel_transfer.h`; sabit genişlikli, packed ve
static_assert kontrollüdür. Flag OFF iken handler kaydı/API yoktur.
Kanal 1–32, sıfır olmayan istek kimliği ve tam uzunluk zorunludur.
Sunucu gerçek GAME/PC, saniyede en çok bir istek, farklı kanal, bağlı P2P hedefi
kontrol eder. Zindan/private map, parti, ölü/stun/observer, açık işlem/quest,
warp/refine/dragon soul, logout sayacı ve son saldırı/düşman darbesinden 10 saniye içinde geçiş
reddedilir. CanWarp mevcut takas/pazar/depo/cube ve portal cooldown kontrollerini
korur. Hedef IP/port sunucuya istemci tarafından gönderilmez.

Onay: karakter kasıtlı çıkış olarak işaretlenir; reconnect zindan kaydı
oluşturulmaz. Bir saniyelik kapanış sırasında PONG dışında yeni GAME paketleri
işlenmez. Normal DESC::Destroy sırası karakter/item/quest kaydını GD LOGOUT'tan
önce aynı DB bağlantısına yollar. DB mevcut peer/account/play ve oyuncu save
session kontrolleri yeni yüklemeyi doğrular; bu PR DB kaydetme kodunu değiştirmez.
İlk yeni auth denemesi iki saniye sonra başlar. DB/logout gecikmesinde başarı
varsayılmaz; mevcut sınırlı retry/failure yolları kullanılır.

İstemci yalnız hâlen beklenen kimlik/hedefin üç saniye içindeki cevabını kabul
eder. Onay yeni auth açar; aynı PID iki taze karakter tablosunda doğrulanır.
Yeni kanalın taze tablosundaki doğru map-core adresi kullanılır. Başarılı GAME
girişinde kanal adı güncellenir. Yinelenen/geç/istenmeyen cevap yok sayılır;
ret oyunda bırakır. İptal, timeout ve başkasının girişi mevcut reconnect
temizleme yolunu kullanır. Eşya/yang/ödül paketleri tekrar gönderilmez.

## Doğrulama ve açılma şartı

19 CTest grubu: gerçek üretim C++ izin/dispatch ve display işlemleri, Python
kontrol kayıt/çakışma/focus/unplug, gerçek kontrol/ayar penceresi LTR/RTL sınırları,
kanal istek/cevap/PID/map-core, ekran flag'i kapalı kanal sekmesi ve önceki
reconnect/ölçek/reset regresyonları.
Native pencere/DX9 testleri gerçek Win32/D3D kullanır; controller/DB/network
birimleri taşıma ve cihaz stub'ları kullanır. Bunlar canlı oyun testi değildir.
Tam MSVC ON/OFF ve Linux game/db + izole MariaDB sonuçları PR'da yazılır.

Canlı bayraklar açılmadan görev dosyasındaki gerçek istemci/monitör/gamepad,
iki kanal + auth/DB, server açılışı/syserr ve zindan/ödül dupe testleri yapılmalı.
Migration yok; canlı DB'ye veya Desktop kurulumuna dağıtım yapılmadı.
UI/protokol uyumu için iki uç aynı flag ile dağıtılır; geri dönüşte flagler OFF,
`controls.json` kişisel tercih dosyası korunabilir. Faz sonu Claude review'ı ve
merge tamamlanmadan bağımlı Envanter PR'ı açılmaz.
