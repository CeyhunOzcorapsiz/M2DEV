# Ayarlar 02/3 — ölçek, arama ve güvenli yeniden bağlantı

Taban: #26 merge, `933c1435`. Aynı fazın üçüncü dilimi; Envanter içermez.

## Özellikler ve kapılar

- Arama: Türkçe büyük/küçük harf ve aksan normalizasyonu, tüm sözcüklerle eşleşme,
  sayfalı sonuçlar, ilgili sekmeye geçiş, sonuç yok ve temizleme. Yalnız derlenmiş
  özellikler listelenir. Mevcut `ENABLE_MODERN_UI` menüsündedir.
- Varsayılan görünüm: gölge/sis/kamera, sesler ve görünüm izinleri hazırlanır;
  Uygula kaydeder, ESC/kapatma geri alır. Pencere/monitör/CPU-GPU tercihi korunur.
- `ENABLE_UI_SCALE`: varsayılan OFF; `ENABLE_WINDOW_RESIZE` gerektirir.
  %100/%125/%150 **yeniden başlatmada** uygulanır. Uygula atomik config kaydına
  dahildir; önizleme açık pencerelerin koordinatlarını değiştirmez. Mantıksal ekran
  800×600 altına inecekse %100 kullanılır. Boyut küçültme/topoloji değişimindeki bu
  güvenli dönüşün gerçek HUD yerleşimi ayrıca kabul edilmelidir.
- Dünya ve text-tail çizimi fiziksel piksellerde kalır; UI katmanları ve yazılım
  imleci aynı mantıksal projeksiyonu kullanır. Fare/drag, tooltip ekran sınırları ve
  hardware scissor dönüşümü eşleşir. Dış dünya projeksiyonundan gelen pazar tabelası
  ve dünya text-tail seçimi iki yöndeki dönüşüm API'lerini kullanır. Sayısal çarpım
  int64 ara değer kullanır; viewport, kamera ve backbuffer ölçekle değiştirilmez.
- `ENABLE_AUTO_RECONNECT`: istemci ve game varsayılan OFF; tercih de başlangıçta
  kapalıdır. Açılınca yalnız Game aşamasındaki beklenmeyen kopma toparlanır.
  Açıkça çıkış, başka yerde giriş, auth reddi veya İptal döngüyü durdurur.

## Yeniden bağlantının güvenlik sınırı

1. En çok üç deneme; 2/4/8 saniye bekleme, her auth denemesinde 10 saniye sınır.
   Game çekirdeğinin güncel PID tablosu onaylanınca harita/asset yüklemeye 45 saniye
   verilir; başarılı auth, yavaş harita yüklemesi yüzünden 10 saniyede kesilmez.
   Başarısız denemede iki bağlantı ve eski login key temizlenir. Geç yanıtlar
   kapatılan transport'tan işlenmez. Mevcut stream'in bellekteki kimlik bilgileriyle
   auth çekirdeğinden **yeni** anahtar alınır; diske şifre/token eklenmez.
2. `PHASE_SELECT`, `LOGIN_SUCCESS` öncesinde gelebilir: otomasyon yeni tablo
   bildirimini bekler. Aynı PID yeni hesap tablosunda tek bir slotta bulunmalıdır.
   Sonraki game çekirdeği tablosu da doğrulanmadan CHARACTER_SELECT gönderilmez.
3. Dönüş hedefi önceki game çekirdeğidir. DB kaydı çıkış konumunu işaret etse bile
   yeni hesap tablosu bu çekirdeğin adresini kaybettirmez. Anahtar ve hesap/PID
   sahipliği mevcut LOGIN2 / GD LOGIN_BY_KEY ve CHARACTER_SELECT yollarında
   sunucuda doğrulanır; yeni paket/header veya chat komutu yoktur.
4. Sunucu yalnız GAME aşamasındaki soket okuma/yazma hatası, EOF veya pong zaman
   aşımında hesap/PID, instance ID, map ve konum için 90 saniyelik,
   yalnız bellekte tutulan kayıt oluşturur. En çok 4096 kayıt; süresi dolanlar
   temizlenir. Son üyenin çıkışı yalnız geçerli kayıt süresince zindanı tutar.
   PlayerLoad ayrıca hesap tablosundaki PID sahipliğini kontrol eder. Dönüş
   kaydı başarılı `Show`/harita girişinde tek kez tüketilir; yükleme sırasında tekrar
   kopuş özgün 90 saniyelik başvuru süresini uzatmaz. Başvuru geçerliyken yükleme
   için instance'a en az 45 saniye yaşam süresi tanınır (son başvurudan en fazla
   45 saniye ek tutma). Instance ID/map eşleşmesi zorunludur; geri kullanılan
   özel map numarası başka zindana erişim sağlamaz. Destroy kayıtları iptal eder.
   Başarılı `WarpSet` ayrı bir bastırma bayrağı koyar; özel map karakterlerinde
   zaten dolu olan `m_posWarp` kopuş nedeni sayılmaz. Tamamlanan logout/quit/
   karakter seçimi de kaydı bastırır ve eski başvuruyu siler. İptal edilen veya
   henüz tamamlanmamış çıkış sayacı gerçek kopuş hakkını kaybettirmez.
   Başarısız warp isteği hakkı bastırmaz. Normal `WarpEnd` sonrası bayrak temizlenir.
   Yönetici/protokol kapatması yeni kayıt oluşturmaz. Yükleme sırasında kopuş
   varsa özgün başvuru korunur; yeni 90 saniyelik süre başlatılmaz.
5. Süre aşımı, instance destroy, farklı çekirdek veya sunucu restart'ı için mevcut
   güvenli çıkış/valid-location yolu geçerlidir. Bu uygulama zindanı restart
   sonrasında kalıcı olarak geri yüklemez. Parti üyeliği ve mevcut quest aşaması
   sunucunun mevcut akışındadır; canlı parti/quest kabulü gereklidir.
6. Oyun/item/yang/ödül paketi saklanmaz ve yeniden oynatılmaz. Yeni ödül verme
   yolu yoktur. Eski quest'lerin login/logout davranışı ve boss ödülünün bir kez
   verilmesi canlı test edilmeden doğrulanmış sayılmaz. Login-key değerleri game/db
   LOGIN_BY_KEY loglarından çıkarıldı; yetkilendirme davranışı değiştirilmedi.

## Doğrulama

`tools/tests/overhaul02`: üretim layout/fare/kırpma/render yönlendirmesi ON/OFF;
config round-trip ve kayıt hatası; Python önizleme/arama/flag görünürlüğü/tercih
geri alma; retry sınırı/tekrarlanan failure/iki güncel PID kontrolü; sunucu kayıt
sahipliği, TTL sınırı, tek tüketim, map tekrar kullanımı ve bellek sınırı.
Önceki hidden Win32 ve gerçek DX9Ex kaynak reset testleri korunur.
Üretim `WarpSet`, `ExitToSavedLocation`, kat geçişi functor'ları, köyde dirilme
dalı, `timed_event`, transport kapanma ve `RememberReconnect` yolları sahte
harita/transport ile native regresyonda çalıştırılır. Aynı-map `Show` geçişi
socket'i kapatmaz; sonrasındaki gerçek kopuş geri dönüş kaydı oluşturabilir.
Gerçek SettingsDialog oluşturucusu native UI stub'larıyla iki flag durumunda,
LTR/RTL, kontrol/metin sınırları ve arama sonucundan sekmeye geçiş için çalıştırılır.

Bu testler gerçek oyun hit-test/tooltip/drag, HUD, multi-DPI, parti-zindan ve ödül
kabulünün yerine geçmez. Flag varsayılanlarını açmak veya Desktop oyun kuruluma
dağıtmak için bu kabul ve Claude review gerekir. Canlı veritabanına dokunulmaz;
migration yoktur. Linux CI kapsamı game/db + MariaDB olarak kalır; game reconnect
ON ile derlenir, OFF yerelde kontrol edilir.

## Açık faz işleri

Plana göre çözünürlük listesi, kısayol çakışmaları/gamepad ve hızlı kanal değişimi
ayrı Ayarlar dilimleri olarak açıktır. Gerçek exclusive fullscreen/adapter geçişi
ve önceki iki dilimin oyun içi kabulü de açıktır. Bu PR tüm Faz 2'nin bittiği veya
Envanter'e geçiş onayı anlamına gelmez.
