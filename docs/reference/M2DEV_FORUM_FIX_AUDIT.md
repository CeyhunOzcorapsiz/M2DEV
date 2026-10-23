# metin2.dev hata düzeltmeleri denetimi (2026-10-23)

metin2.dev "Bug Fixes" bölümünde bildirilen sunucu çökmeleri, dupe ve doğrulama açıkları bizim kodda tek tek arandı. Forumdaki kod alınmadı: her bulgu bizim kaynakta doğrulandı ve kendi düzeltmemiz yazıldı.

Test ortamı: izole sunucu (MariaDB 33317). Derleme `python tools/dev/m2dev.py derle`. Açılış, giriş, 20 sn savaş ve relog sonrası syserr temiz.

## Uygulanan düzeltmeler

| Konu | Bizde durum | Düzeltme | Dosya |
|---|---|---|---|
| Sahte balıkçılık paketi her yerde kabul ediliyor (CLAUDE.md #4) | Vardı: sunucu yalnız oyuncunun hücresine bakıyordu; 400 birim ilerideki nokta hesaplanıp kullanılmıyordu | Ölü/sersem/binekli oyuncu reddedilir; önündeki 2–7 m'de su (ATTR_WATER) aranır; harita veya sektör yoksa reddedilir | `game/char.cpp` `CHARACTER::fishing` |
| fishing.txt son satırı satır sonsuzsa açılışta çökme | Vardı | `strrchr` sonucu kontrol edilir | `game/fishing.cpp` |
| Bağlantısı kopan oyuncuya balık paketi (boş işaretçi) | Vardı, 2 yerde | `GetDesc()` kontrolü | `game/fishing.cpp` |
| `FishingPractice` oltayı boş kontrolü dışında kullanıyor | Vardı | `if (rod)` | `game/fishing.cpp` |
| Tabloda satırı olmayan balık boşuna tüketiliyor (`UseFish`/`Grill`) | Vardı | İndeksin balığın kendi satırına denk geldiği doğrulanır | `game/fishing.cpp` |
| `CreateItem`: adet kontrolünden önce VID/ID haritalarına kayıt (hayalet eşya riski) | Vardı | Önce `SetCount`, sonra kayıt | `game/item_manager.cpp` |
| `DestroyItem`: PID ile VID haritasında arama | Vardı | `FindByPID` | `game/item_manager.cpp` |
| `for_each_entity`: silinen yineleyiciyi artırma (tanımsız davranış) | Vardı | `erase` dönüşü kullanılır, boş varlık da temizlenir | `game/sectree.h` |
| `event_process`: kuyruk elemanı silindikten sonra geri çağrıdan `event_cancel` serbest belleğe yazıyor | Vardı | Silmeden hemen sonra `q_el = NULL` | `game/event.cpp` |
| Boş `when enter/leave` bloğu `set_state` sırasında çöküyor | Vardı | Boş betik çalıştırılmaz | `game/questnpc.cpp` |
| Ödül sahipliği: toplam hasar 32 bit'te taşar (dünya boss'u, uzun dövüş) | Vardı | Toplam ve karşılaştırma 64 bit | `game/char_battle.cpp` `CHARACTER::Reward` |
| `QUERY_BOOT`: boş tablo vektöründe `&v[0]` | Vardı, 13 yerde | `v.data()` (RingBuffer sıfır uzunluğu yok sayar) | `db/ClientManager.cpp` |

## Zaten düzeltilmiş veya bize uymayanlar

| Konu | Neden |
|---|---|
| Sunucu zamanlayıcı iptalinde çift artırma | `CancelServerTimers` önce toplayıp sonra siliyor |
| `number_ex` | Xoshiro128++ ve `uniform_int_distribution` kullanıyor |
| Paket şifrelemede yeniden ayrılan tampona sarkan işaretçi | `DESC::Packet` yeniden yazılmış; işaretçi tutulmuyor |
| `TEMP_BUFFER` kopyalama | Sınıf ham tampon değil, değer olarak `RingBuffer` tutuyor |
| Evlilik yöneticisi use-after-free (db) | db'de evlilik yöneticisi yok (temizlik 2) |
| İsim değiştirme dupe'u | Bizim isim değiştirme akışı DB onayını bekliyor (commit `6f4c5db6`) |
| Dragon Soul / küp yenileme dupe'ları | Dragon Soul emekli; küp yenileme yok |
| WEAR_SHIELD / WEAR_UNIQUE yer değişimi | İstemci ve sunucu tutarlı; yalnız adlandırma. Yeni eşya kataloğunda (K31) düzeltilecek |

## Açık işler

1. **LoginByKey sınırsız (CLAUDE.md #1, kritik).**
   - **Durum:** Anahtar geçerli ve hesap çevrimiçi değilse istek her an kabul ediliyor.
   - **Risk:** Hileli istemci, çıkış işlenir işlenmez başka kanala geçebilir. Oyun hafızasında durum tutan sistemlerle (depo, posta, pazar, kanal değiştirme) birleşince dupe riski doğar.
   - **Plan:** Oturum akışına "beklenen yeniden giriş" işareti eklenir: ilk giriş (auth), ışınlanma ve kanal değiştirme bu işareti verir. db `QUERY_LOGIN_BY_KEY` işaretsiz isteği reddeder ve işareti tek kullanımda tüketir. game ve db paketleri birlikte değişir.
   - **Test:** relog, kanal değiştirme ve ışınlanma senaryolarıyla.
2. **Ticaret "hayalet dupe" bildirimi.** Bizim `CExchange::Done` eşyayı taşıdığı anda kaydediyor; forumdaki sıra sorunu bizde yeniden üretilemedi. Ticaret testlerine iki oyunculu senaryo eklenir.
3. **Bekleme:** `CLoginData` sızıntısı (db). Uzun süre açık db'de bellek büyür. Oturum akışı işiyle (madde 1) birlikte ele alınır.

## İstemci tarafı (Faz D'ye)
- Pencere odağını kaybedince takılan tuş.
- Pencere ortalama (Win10/11).
- Eşya toplama vurgusunun yanlış eşyayı göstermesi (`game.py` textTail ile model seçimi).
- Buket ile senkron hasar istismarı (64 bit istemcide etkisiz; kontrol edilecek).
