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

## Gerçek yerel sunucuya otomatik PC denemesi

Bu araç ayrı yerel test kurulumu içindir. Auth/game ve DB
çekirdeklerinin haritaları yüklemeyi bitirmesini bekleyin; portun dinlemesi tek
başına hazır olma kanıtı değildir. MariaDB CLI yolu `tools/unity/live_fixture.py`
içinde belirtilir; varsayılan bağlantı `127.0.0.1:3307`, yerel test instance'ıdır.
`instance.json` ve sunucunun gerçek `@@datadir`/port bilgisi eşleşmeden hesap
yazılmaz. Normal geliştirme veritabanına işaret etmek hata verir. Araç migration
çalıştırmaz ve mevcut hesap/karakterlerin şifresini değiştirmez.

PC build sonrasında depo kökünden:

```powershell
python tools/unity/prepare_test_database.py
python tools/unity/prepare_test_runtime.py --start
python tools/unity/live_fixture.py --pair build/unity-pc/Rokin2.exe --rokin-live -screen-fullscreen 0 -screen-width 1280 -screen-height 720
python -m unittest discover -s tools/unity/tests -v
```

Hazırlık yalnız şema/rutinleri ve izin listesindeki statik prototipleri 3306'dan
okur; hesap, karakter, eşya, GM veya oyuncu işlem kayıtlarını kopyalamaz. Ayrı veri
klasörü `build/unity-test-db/data` olur; var olan hedef klasörü silmez/üzerine yazmaz.
Test auth/game çekirdekleri de bu instance'a bağlanmalıdır; varsayılan test portları
21000/21011'dir. Normal `_oyna.bat` test kurulumunu başlatmış sayılmaz.
`--db-port`, `--account-db`, `--player-db`, `--db-user`, `--mysql`,
`--instance-manifest`, `--auth-port` ve `--game-port` ayarlanabilir. DB adları
manifestle ve test sunucusunun SQL ayarlarıyla eşleşmelidir.

İki yeni, GM olmayan test hesabı/karakteri oluşturulur. Şifreler yalnız bellek ve
çocuk süreç ortamında bulunur; dosya/komut satırına yazılmaz. Karakterler map 41'de
test için başlatılır. İsteğe bağlı `ROKIN_LIVE_SPAWN_X/Y` yalnız sınırlı yerel test
bölgesinde kabul edilir. `ROKIN_LIVE_SERVER_VERSION` varsayılanı `1215955205`tir;
gerçek sunucunun sürümü farklıysa açıkça ayarlayın, sunucu kontrolünü kapatmayın.

Windows Unity player içinde bir oyuncu ve ayrı şifreli bağlantısı olan gözlemci
giriş yapar; slot 0'ı seçer. MOVE ve WAIT ancak diğer istemci sunucudan aynı VID ve
koordinatları alınca geçer. Canlı mob'a küçük normal adımlarla yaklaşılır; savaş
başarısı seçilen hedef için pozitif GC hasarı gerektirir. GM/warp/bedelsiz eşya
komutu kullanılmaz. Bu, klavye/fare veya animasyonun elle testi değildir.

Her deneme `build/unity-live/runs/<run-id>/` altında ayrı JSON ve PNG bırakır;
önceki başarısız denemelerin üstüne yazmaz. Windows Unity'nin çıkış kodu sıfır
olsa da eksik, eski, başarısız veya hasarsız kanıt hata sayılır. Her iki test hesabı
sonunda yalnız ayrı test instance'ında BLOCK durumuna getirilip doğrulanır;
kayıtlar denetim için tutulur. Yerel
quest'lerin kendiliğinden verdiği test eşyaları bu hesaplarda kalabilir. Mevcut
oyuncuların eşyalarına dokunulmaz. Test sırasında yeni sunucu binary'si kullanmak,
ana klasörün eski branch'ini veya başlatıcısını güncellemiş olmak değildir.

`tools/unity/LiveServerProbe` aynı gerçek TCP girişini .NET altında teşhis etmek
içindir; Unity veya tam oyun kabulünün yerine geçmez. Ayrıntılı sonuçlar:
[16 Ekim yerel kabul raporu](../docs/reference/U04_LIVE_ACCEPTANCE_2026-10-16.md).
Sonraki güvenlik düzeltmesi ve eski 23/24 hesapları için temizlik planı:
[test veritabanı ayrımı](../docs/reference/U04_TEST_ISOLATION_2026-10-16.md).

`prepare_test_runtime.py` kurulu sunucunun içerik kopyasını `build/unity-test-runtime/`
altında hazırlar, güncel tracked prototipleri kopyaya uygular; asıl kurulumun
dosyalarını değiştirmez. `build/server-live/bin/game.exe` ve `db.exe` güncel
kaynaklardan derlenmiş olmalıdır. Test DB servis parolası yalnız ignore edilen
özel config alanında kalır; oyun hesabının parolası değildir. Mevcut runtime
klasörünü veya kullanımda olan test portlarını ezmez. Süreç kayıtları
`runtime.json` içindedir; kapatırken PID ile exe yolunu birlikte doğrulayın.
Windows'ta `socket_bind` düzeltmesi olmadan loopback config yeterli değildir.
Dinleme ve ilan adresleri ayrıdır: game `BIND_IP` yok/boş/`0` ise wildcard
dinler; `PUBLIC_IP` ilan adresidir ve bind için kullanılmaz. İzole runtime her
ikisini açıkça `127.0.0.1` yapar. Ayrıntı ve normal localhost giriş kanıtı:
[review düzeltmesi](../docs/reference/U04_BIND_ADDRESS_REVIEW_FIX_2026-10-16.md).

Tam mühür/loot/relog kabulü için fixture DLL'sini ayrıca derleyin
(`ROKIN2_CRYPTO_TEST_FIXTURE=ON`, `build/secure-native/Release`); bu DLL yalnız
Python seeding/otomatik protokol testlerinde kullanılır, PC player'a kopyalanmaz.
Player her zaman fixture export'u olmayan üretim DLL'sini kullanır:

```powershell
$env:ROKIN_LIVE_SPAWN_X='957300'
$env:ROKIN_LIVE_SPAWN_Y='247000'
python tools/unity/live_fixture.py --pair --systems -- build/unity-pc/Rokin2.exe --rokin-live -screen-fullscreen 0 -screen-width 1280 -screen-height 720
```

Bu test yalnız kendi yeni karakterine mühür/öğrenilmiş beceri fixture'ı ekler.
Kopya runtime'da mob 101/171 HP'si 1200, kontrollü limit drop'u 27001'dir;
üretim denge/kazanım oranı kabulü değildir. Mühür hücresi 256 ve hücre-0
sentinel'i, GC ile takma/çıkarma, gerçek Tempo hasarı, iki istemcili sahiplik,
GC envanter/yerden silme ve iki relog sınanır. Zamanlama üretim
`emblem_rules.h` dosyasından okunur. Test kullanıcı parolası yalnız teşhis
runner'ında sınırlı bir bellek kuyruğunda tutulur; ürünün hatırla seçeneği
parola saklamaz. Kalıcı SQL kontrolü normal DB cache flush sonrasında ayrıca
yapılır; yalnız iki relog diske yazma kanıtı sayılmaz.

Sonuç ve kalan kapılar: [mühür/loot/relog kabulü](../docs/reference/U04_SEAL_LOOT_RELOG_2026-10-16.md).
