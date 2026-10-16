# Rokin2 Unity — PC teknik sahnesi

Bu teslim U04'ün PC sahne hazırlığıdır. Gerçek harita, karakter modelleri,
animasyonlar, mühür ekranı veya tam oyun kabulü tamamlanmış değildir. Oyuncu,
mob/metin ve ganimetler şimdilik Unity'nin kendi geometrileriyle gösterilir;
üçüncü taraf oyun varlığı kullanılmaz. Test düzlemi gerçek sunucu terrain'i değildir.

## Kurulum ve çalıştırma

Proje sürümü Unity **6000.0.85f1**, Windows x64'tür. Editor kurulumu ve Unity
lisansı etkin olmalıdır. Projeyi açmadan önce `Native~/README.md` içindeki MSVC
üretim plugin'ini `ROKIN2_CRYPTO_TEST_FIXTURE=OFF` ile derleyin.

Editor çıkış kodu **198** ve `No valid Unity Editor license found` mesajı
verirse Unity Hub'da hesap girişi ve uygun lisans etkinleştirmesi gerekir.
Bu durum çözülmeden import/derleme/test geçmiş sayılmaz. Şifre veya lisans
anahtarını dosyalara/PR'a koymayın.

Depo kökünden:

```powershell
./tools/unity/run-pc-tests.ps1 -Action Prepare
./tools/unity/run-pc-tests.ps1 -Action PlayMode
./tools/unity/run-pc-tests.ps1 -Action Build
./tools/unity/run-pc-tests.ps1 -Action Smoke
./tools/unity/run-pc-tests.ps1 -Action Launch
```

Farklı kurulumlar için `-UnityExe '.../Editor/Unity.exe'`, farklı üretim plugin
yolu için `-NativePlugin '.../rokin2_crypto.dll'` verilir. Script test export'lu
DLL'yi reddeder. Hazırlık `ENABLE_UNITY_TECHNICAL_SLICE` sembolünü ekler; flag
kapalıyken sahne bağlantı kurmaz. Hazırlık ile test/build ayrı Editor süreçlerinde
çalışır; sembol değişikliği yeniden derlemeye alınır.

`Prepare`, URP renderer/material varlıklarını ve kaynak sahnenin çalıştırılacak
kopyasını `Assets/Generated/` altında üretir. Editor'da bu klasördeki
`TechnicalSlice.unity` açılır; kaynak sahnedeki material alanları hazırlık öncesinde
boştur. Üretilmiş varlıklar, DLL, Editor önbelleği ve build çıktıları Git'e girmez.

PC çıktısı `build/unity-pc/Rokin2.exe` olur. Aynı klasörde Editor logları,
`playmode.xml`, `build-result.txt`, smoke çalıştırıldığında `player.log`,
`player-smoke.json` ve `scene-smoke.png` bulunur. Smoke yalnız başlangıç ekranı,
renderer ve native şifreleme kitaplığı yüklemesini sınar; sunucuya bağlanmaz.
Görüntü kontrolü görünür bir Windows penceresi açar ve bitince kapatır. Gizli
penceredeki siyah frame'in sahte başarı üretmesini önlemek için PNG pikselleri
kontrol edilir; tek renk/boş görüntü hata sayılır. Görsel inceleme ayrıca gereklidir.
Önceki smoke/test kanıtları yeniden çalıştırmadan önce temizlenir.

## Yerel oyun denemesi

- Çalışan auth/game sunucuları `127.0.0.1:11000` / `127.0.0.1:11011` olmalıdır.
  Şifresiz bağlantı istisnası yoktur; mevcut libsodium el sıkışması kullanılır.
- Sunucunun VERSION değerini teknik panelde girin. İstemci sürümü
  `MAIN_CHARACTER` sonrasında, `EnterGame` öncesinde gönderilir; sürüm kontrolü
  sunucuda kapatılmaz. Alan varsayılanı `0` gerçek sunucu sürümü kabulü değildir.
- Mevcut hesabınız ve karakterinizle giriş yapın. Şifre göster/gizle geçicidir;
  şifre dosyaya yazılmaz ve gönderim/kopma sonrasında panelden temizlenir.
- Dünyaya tıkladıktan sonra WASD hareket, mob/metin seçimi + Space saldırı,
  yerdeki sarı küpe tıklama ganimet toplama isteği gönderir. Ganimetin kaldırılması
  ve envanter güncellenmesi yalnız sunucunun GC cevaplarıyla gerçekleşir.
- Hareket için sunucu saati beklenir. Hız, temsili prediction içindir; gerçek
  race motion hızı, çarpışma ve terrain henüz bağlı değildir. Sunucu entity
  snapshot'ı yerel tahminle değiştirilmez. Bu sahne normal oyun build'i değildir.
- Relog yeni auth girişi ister; önceki entity/ganimet görselleri kaldırılır.

## Testlerin kapsamı

`.NET` testleri protokol, oturum, saat ve koordinat kodunu derler; Unity sahne,
Editor ve render kodunu derlemez. C++ wire testleri üretim struct boyutlarını
karşılaştırır. PlayMode testleri sentetik entity/ganimet verisiyle görsel
bağlantıyı sınar; çalışan game/db sunucusu kabulü değildir.

Gerçek giriş → hareket → savaş → mühür → loot → relog, kalıcılık, iki oyunculu
loot yarışı, Android ve WebGL kabulü `docs/tasks/u04-unity-teknik-dilim.md`
üzerinden ayrıca yürütülür. U04 tamamlanmadan U05/U06'ya geçilmez.
