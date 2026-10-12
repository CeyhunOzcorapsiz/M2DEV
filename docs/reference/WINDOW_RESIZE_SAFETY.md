# Ayarlar ilk dilim — pencere boyutlandırma güvenliği

Taban: #24 merge sonrası `origin/main` d85de163. İstemciye özel;
DB, paket, item/ödül veya sunucu oturumu değişmez. `ENABLE_WINDOW_RESIZE`
CMake seçeneği EterLib/EterPythonLib/UserInterface hedeflerinde birlikte tanımlanır.
Varsayılan OFF, eski yol korunur. Bu belge canlı oyun testi kanıtı değildir.

## Akış

1. ON pencereli modda native kenar sürükleme/maximize açılır; en küçük client
   alanı 800×600'dür. Fullscreen davranışı bu dilimde değişmez.
2. WM_SIZE/WM_EXITSIZEMOVE gerçek GetClientRect boyutunu sıraya koyar.
   WM_EXITSIZEMOVE lParam'ı boyut olarak kullanılmaz; yükseklik bottom-top'tur.
   Minimize ve sıfır/geçersiz boyutlar uygulanmaz; sürükleme sırasında reset yoktur.
3. Process başında en son istek bir kez alınır. Reset ve SetWindowPos sırasında
   gelen WM_SIZE mesajları yeni reset başlatamaz.
4. ResetEx'e onaylı config'in kopyası verilir. API input'u değiştirir/sıfırlar;
   başarıda istenen değerler onaylanır, API'nin değiştirdiği input saklanmaz.
5. Başarısız reset önceki config ile bir kez geri alınır. Başarılı rollback'te
   önceki client boyutu tekrar kurulur; iki reset veya Win32 pencere geri alma
   başarısızsa Process false döner, başka D3D işi başlatılmaz. Bu bir GPU yeniden
   oluşturma sistemi değildir; kalıcı cihaz hatası mevcut ana döngüden çıkıştır.
6. Başarıda device boyutları, viewport/screen matrisi ve app/UI ekran/resolution
   boyutları birlikte güncellenir. Layer UpdateRect hizalı çocukları yeniler.
   Oyun ekranlarının sabit Python koordinatları için gerçek HUD kabulü hâlâ gereklidir.

DX9Ex ResetEx yüzey/texture durumunu korur; klasik DX9 lost-device yaklaşımıyla
tüm DEFAULT kaynaklarını silmek uygulanmaz. Kaynak: [Microsoft ResetEx](https://learn.microsoft.com/en-us/windows/win32/api/d3d9/nf-d3d9-idirect3ddevice9ex-resetex).
Reset input mutasyonu, aynı oluşturma thread'i ve tekrar giren Windows mesajları
bu API sözleşmesine göre ele alınır. Browser/fullscreen legacy reset yolları bu
dilimin kapsamına girmez; mod/profil değişimi diliminde birlikte incelenecektir.

## Doğrulama

`tools/tests/overhaul02`: native ResetEx başarı/input mutasyonu, başarısız yeni
boyut + başarılı/başarısız rollback, fullscreen/geçersiz boyut reddi, 1000 isteğin
son değere birleşmesi. İkinci test gerçek OnSizeChange/QueueClientResize/
ApplyPendingClientResize kaynaklarını sahte Win32/device ile derler; minimize,
sürükleme, UI boyutları, nonzero rect kökeni, tekrar giriş, maximize rollback ve
AdjustWindowRectEx/SetWindowPos hatalarını kapsar. Release kontrolleri assert
üzerinden derlemede kaldırılmaz.

Yerel native testler 4/4 geçti: ayrıca gizli ve izole Win32 penceresinde gerçek
HAL DX9Ex cihazı 1024×768, 1280×720 ve 800×600 resetleri tamamladı; DEFAULT
texture/vertex buffer tanımları her reset sonrasında korunuyordu. Bu probe gerçek
oyun haritası, HUD veya oyun kaynaklarının tamamının test edildiği anlamına gelmez.
HAL cihazı oluşturulamayan ortamda probe 77 ile açıkça skipped döner.
Gerçek GrpDevice fonksiyonunun regresyonu da derlenir: boyut değişmiyorsa
reset/render-state işi yapılmaz; iki reset başarısızsa hiçbir state/viewport
çağrısı yapılmaz. Başarı ve rollback yollarındaki cache/viewport güncellemesi sınanır.

MSVC ON/OFF ve Linux/MariaDB CI sonuçları PR açıklamasına yazılır. Gerçek oyun,
gölge/texture, HUD/tooltip/hit-test, DPI/monitör/alt-tab kabulü yapılmadı.
Flag açılmış test exe'si build klasöründedir; masaüstündeki oyun kurulumuna
kopyalanmaz. Rollback dağıtım açısından önceki binary veya flag OFF derlemesidir.
Config dosyasına boyut yazılmaz; kullanıcı onayı ve kalıcı konum sonraki dilimdir.
