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

## LoginByKey kısıtlaması (uygulandı)

Önceden LoginByKey, anahtar geçerli ve hesap çevrimiçi değilse her an kabul ediliyordu. Hileli istemci çıkış işlenir işlenmez başka kanala geçebiliyordu; bu, oyun hafızasında durum tutan sistemlerle (depo, posta, pazar) birleşince dupe riski demek.

Artık bu giriş tek kullanımlık bir izin:
- **İzni veren olaylar:**
  - auth girişi;
  - karakter seçme ekranından çıkış (dünyada karakter yok; istemci seçilen karakterin çekirdeğine bağlanır);
  - ışınlanma (`WarpSet` istemciyi gönderirken işaretler);
  - kanal değiştirme;
  - `ENABLE_AUTO_RECONNECT` açıkken devam ettirilebilir ağ kopması.
- **Kayıt:** game bunu `TLogoutPacket::allowRelogin` ile bildirir; db `CLoginData`'da tutar ve `QUERY_LOGIN_BY_KEY` izni tüketir.
- **Kapanan yollar:** normal çıkış, yönetici kapatması ve oyun içindeyken istemci kaynaklı kopma sonrası anahtar reddedilir ("LOGIN_BY_KEY without an expected relogin"); istemci auth'a döner.

Test (izole sunucu):
- auth → seçim → karakter çekirdeğine yeniden bağlantı → `/warp` ile başka haritaya ışınlanma: üç giriş de kabul edildi, oyuna girildi.
- Seçim ekranı kuralı eklenmeden önceki denemede, beklenmeyen giriş db tarafından reddedildi; reddetme yolu bununla doğrulandı.

## Açık işler

1. **Ticaret "hayalet dupe" bildirimi.** Bizim `CExchange::Done` eşyayı taşıdığı anda kaydediyor; forumdaki sıra sorunu bizde yeniden üretilemedi. Ticaret testlerine iki oyunculu senaryo eklenir.
2. **`CLoginData` sızıntısı (db).** Uzun süre açık db'de bellek büyür. Ayrı bir iş olarak ele alınır: çıkışta, yeniden giriş izni yoksa veri silinebilir.

## İstemci tarafı (Faz D'ye)
- Pencere odağını kaybedince takılan tuş.
- Pencere ortalama (Win10/11).
- Eşya toplama vurgusunun yanlış eşyayı göstermesi (`game.py` textTail ile model seçimi).
- Buket ile senkron hasar istismarı (64 bit istemcide etkisiz; kontrol edilecek).
