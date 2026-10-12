# Pencere modları ve onay güvenliği

`ENABLE_WINDOW_RESIZE` varsayılan OFF. Sadece yerel istemci ayarları;
DB/migration, sunucu ve paket değişikliği yoktur.

- **Pencereli:** kenarlardan boyutlandırma; onayda mevcut client boyutu kaydedilir.
- **Kenarlıksız:** seçili monitörün desktop rect'i, görev çubuğu dahil. Önceki
  pencereli boyut config içinde korunur; tekrar pencereli seçince geri gelir.
- **Tam ekran:** mevcut legacy ChangeDisplaySettings yolu, yalnız birincil ekran.
  Geçiş ve bu moddan çıkış yeniden başlatma ister. Gerçek exclusive DX9 modu değildir.
- Monitör indeksleri yalnız UI seçimidir; config Win32 aygıt adını saklar.
  Eksik/çıkarılan monitör primary fallback; konum work area'ya sığdırılır.
- Konum monitörün work area'sına göre kaydedilir. Negatif desktop origin desteklenir.
  Mevcut konum seçimi + Konumu kaydet düğmesi son sürüklenen konumu tekrar kaydeder.

Önizleme sırasında native `GetTickCount64` ile 15 saniye tutulur. ESC, kapatma,
seçim değiştirme ve süre aşımı önceki WINDOWPLACEMENT, stil ve backbuffer boyutunu
getirir. WM_SIZE/WM_DISPLAYCHANGE doğrudan ResetEx çağırmaz. Açık ekran eylemleri
oyunun ana thread'indeki UI işleyicilerinde yeniden giriş korumasıyla uygulanır. Topoloji değişimi ana döngüde önizlemeyi
iptal eder ve mevcut stil ile erişilebilir ekran düzeni kurar. Kayıt hedef monitörünü
tekrar doğrular. Ayar dosyası atomik SaveConfig ile değiştirilir; hata config ve pencereyi
geri alır. Geri dönüş/reset de başarısızsa sonraki frame/render çalışmaz.

Tam ekranın yeniden başlatma ayarı önizleme boyunca masaüstünü değiştirmez;
iptal yalnız bekleyen seçimi kaldırır, gereksiz device reset yoktur.
Flag OFF istemcide native display API yoktur, Ekran sekmesi görünmez; mevcut
üç sekme ve eski WINDOWED yükleme/kaydetme devam eder. Yeni config anahtarları
OFF derlemede yok sayılır. Flag ON eski WINDOWED anahtarından mod türetir.

## Doğrulama

`tools/tests/overhaul02`: 7 CTest grubu. Production display fonksiyonları izole,
gizli Win32 pencerede gerçek stil/yerleşim API'leri ve kontrollü reset/kayıt sonuçları
ile çalıştırılır. UI işleyicileri sahte oyun modüllerinde akış testinden geçer.
Config fonksiyonları ayrı geçici dizinde round-trip, eski WINDOWED uyumu, aralık
sınırları ve salt okunur dosyada atomik yazma hatasına karşı test edilir.
Ayrı DX9Ex probe gerçek HAL cihazda resize sonrası texture/vertex buffer'ı kontrol eder.
Bunlar gerçek oyundaki HUD/DPI, çoklu fiziksel monitör veya alt-tab kabulü değildir.
Gerçek oyun kabulü görev dosyasında açık; flag açılmaz, Desktop kurulumuna dağıtılmaz.
