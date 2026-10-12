# UI-04 — Grafik, ses ve yerel oyun ayarları

Branch: `codex/ui-04-settings`. UI-03 PR #6 merge edildi; PR #7 doğrudan main tabanlı, Ready for review.
Sistem seçenekleri modern Grafik/Ses/Oyun sekmelerine taşınır. Sosyal izinler ve
mevcut eski Oyun Seçenekleri ekranı UI-05 kapsamında kalır; PvP geliştirilmez.
Yeni paket, sunucu sistemi veya migration yok. Flag: `ENABLE_MODERN_UI`.

## Kabul kriterleri

- [x] Ortak modern panel, buton durumları, seçili seçenek ve okunabilir yerleşim.
- [x] Gölge 0–5, sis 0–2, kamera yakın/uzak ve iki ses düzeyi gerçek motor API'lerine bağlı.
- [x] Düşük/Orta/Yüksek yalnız gölge/sis/kamera değiştirir; ses ve oyun tercihlerini korur.
- [x] Seçimler Uygula'ya kadar bekler; 15 saniyelik önizleme süre/ESC/kapatma/yeni seçimde geri döner.
- [x] Uygula kaydeder; yazma hatası eski dosyayı ve aktif ayarları korur; yeniden deneme mümkündür.
- [x] Kamera tercihi `CAMERA_DISTANCE_INDEX` ile native config'e yazılır ve oyun açılışında okunur.
- [x] CPU/GPU önizlenmez; kayıttan sonra yeniden giriş bilgisi verilir, otomatik çıkış yapılmaz.
- [x] CPU/GPU görünümü aktif haritadan farklı olsa da kayıtlı seçim tekrar açılışta gösterilir.
- [x] Çözünürlük salt okunur; uygulanamayan VSync/FOV/ölçek seçenekleri eklenmez.
- [x] Müzik parçası seçimi mevcut bağımsız davranışı korur; hemen kaydettiği açıkça belirtilir.
- [x] Python davranış/yerleşim testleri ve native kayıt kodunun flag açık/kapalı testleri.
- [x] MSVC Release UserInterface derlemesi.
- [ ] Gerçek oyun görsel/FPS, ayar önizlemesi ve yeniden başlatma testleri.
- [ ] Tam istemci native flag kapalı derleme ve Claude review.

## Elle test listesi

- [ ] ESC menüsü → Sistem Seçenekleri; üç sekme, hover, seçim, sürükleme, kapatma.
- [ ] Her gölge seviyesi, sis/kamera seçimi ve kalite profiliyle gerçek harita/savaş görüntüsü.
- [ ] Önizle, 15 saniye bekle; tekrar önizle/ayar değiştir/ESC/kapat/Uygula akışları.
- [ ] Ses %0/%100, seçilen müzik ve efektler; parça seçiminin bağımsız kalması.
- [ ] Kaydet, pencereyi tekrar aç; relog ve istemci restart sonrası bütün tercihler.
- [ ] CPU/GPU değiştir, kaydet, yeniden giriş; performans/FPS ve terrain görünümü.
- [ ] Config veya BGM dizini yazılamadığında eski dosya ve mevcut ayar korunması.
- [ ] Eski Oyun Seçenekleri ekranına geçerken aktif önizlemenin geri alınması.
- [ ] 1024×768, 1280×720, 1920×1080; RTL, yüksek DPI ve uzun yerel metinler.
- [ ] Flag kapalı istemcide eski sistem ekranı ve config davranışı.

## Doğrulama — 7 Ekim 2026

- MSVC x64 Release `UserInterface`: geçti. Log `m2dev-client-src/build/ui-04-build.log`.
  Vendor Python zlib PDB LNK4099 uyarıları mevcut.
- `tools/ui/check_settings_ui.py`: gerçek UI sınıfı + native stub/Tahoma ölçümü;
  bekleyen seçim, profil, önizleme/zaman aşımı, kaydetme hatası, tekrar açma,
  zemin seçimi, ses sınırları, BGM hata/başarı, kamera açılışı ve RTL sınırları geçti.
- `tools/tests/ui04` Release CTest: 2/2 geçti. Üretimdeki TConfig ve SaveConfig
  gövdesi derlenir; flag açıkken Windows dosya kilidiyle gerçek replace hatası
  oluşturulur ve eski dosyanın korunması doğrulanır. Flag kapalı kayıt da derlenir.
  Bu test tam istemci flag kapalı derlemesi değildir.
- Önizleme `docs/design/previews/settings-ui04.png`: gerçek widget koordinatları,
  mevcut TGA ve Tahoma ile üretilen yerleşim referansı; oyun screenshot'ı değildir.
  Slider çizimi şematiktir. Tekrar üretim: `check_settings_ui.py --preview`.
- Gerçek oyun, restart, düşük donanım/FPS ve Claude review yapılmadı.
- UI-00/UI-01/UI-02/UI-03 Python regresyonları tekrar geçti.
- Sunucu/quest/SQL değişmedi; bu PR için sunucu/quest/migration testleri çalıştırılmadı.

## Deployment

İstemci exe + root paketlerini birlikte güncelle; `uimodernsettings.py` dahil.
Modern flag kapalıysa `uisystemoption.py` içindeki mevcut sınıf kullanılır.
Config kaydı süreç başına geçici dosyaya yazılır, flush/close kontrol edilir ve
Windows atomik replace ile değiştirilir. `config/metin2.cfg` ve `BGM/lastplay.inf`
dağıtımdan önce yedeklenir. Eski exe yeni kamera anahtarını kullanmaz.
Başarılı kayıttan sonra CPU/GPU için yeniden giriş gerekir. Müzik dosyası seçimi,
genel ayar Uygula/Geri al akışından bağımsızdır.

## 12 Ekim main geçişi ve review takibi

- Güncel main d9b98285 üzerine yalnız UI-04 taşındı.
- Native SaveConfig fflush/ferror sonrası _commit(_fileno(fp)) başarısını kontrol eder; hata halinde eski config korunur. Native harness commit hatasını da doğrular.
- uimodernsettings import'u dosya adıyla aynı harf düzenine getirildi.
- UpdateADBoard global ilan sözlüğünü dolaşır; henüz ilan yoksa boş sözlük nedeniyle işlem yapmaz.
- Eski uiOption import'u uisystem.py içinde kalır fakat OptionDialog oluşturulmaz; sistem menüsü uiSystemOption modern facade'ını kullanır. Legacy kamera ayarı modern kaydetme akışına girmez.
- Modern BGM yüklemesi UTF-8 bekler; eski ANSI dosyada ASCII dışı parça seçimi decode edilemezse varsayılana dönebilir. Geçişte parça yeniden seçilip kaydedilmelidir.
- Canlı FPS, config/BGM izin hatası, relog/restart ve tam native flag-off derleme kabulü açık kalır. Codex merge etmez.
