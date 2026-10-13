# Hesap Deposu — Revizyon 03, üçüncü dilim

Ön koşul #30 Malzeme Deposu review/merge; taban güncel main. Bu dilim normal
envanter eşyalarının hesap karakterleri arasında güvenli saklanmasını uygular.
Posta Kutusu ve sıralama sonraki bağımlı PR'lardır; Faz 3 henüz tamamlanmadı.

## Oyuncu akışı ve sınırlar

Envanterde Hesap Deposu düğmesi, çanta ve depo listelerini açar. Dar ekranda
çanta/depo sekmelerine geçilir; ad/vnum araması bütün cursor sayfalarını kapsar.
Aynı vnum'lu iki eşya ayrı kimlik ve nitelikleriyle gösterilir. Seçilen depo
eşyasının tooltip'i bonus/soketleri gösterir. Yatır/çek tam eşyayı/yığını taşır;
parçalı çekme, otomatik stack veya bedel yoktur.

Depo 180 fiziksel hücre, beş sütun ve 45 hücrelik sayfalar kullanır. 1–3
hücreli eşyalar yer kaplar; dikey alan başka eşyayla çakışamaz veya sayfa
sınırını aşamaz. Sayı teknik kapasitedir; ücretli genişletme yoktur.

Weapon/armor, normal use/autouse, material/resource, metin, fish/rod/pick,
skillbook/skillforget, treasure box/key, giftbox ve belt türleri kapsamda.
GIVE/SAFEBOX/SAVE antiflag, vnum aralığı, süre/PC bang limiti reddedilir.
Seviye/STR/DEX/INT/CON limitleri aktarımı engellemez; takılma koşulları değişmez.
Quest, pet, unique, DS/costume ve başka sistemin kimliğine/timer'ına bağlı
türler aktarılamaz. Bunları yeni sisteme taşımak ilgili görevde ayrı kabul ister.

## Kimlik, SQL ve cache sözleşmesi

- Item **ID/adet/vnum, altı SQL socket'i, yedi attribute ve ownership_revision**
  korunur. Game/istemci mevcut üç socket'i kullanır; DB-only socket3–5 tam
  saklanır ve item UPSERT bunları silmez.
- Kaynak sahipli snapshot önce kaydedilir; game eşyayı özel geçici alana alır.
  Kaynak/hedefin bütün dikey hücreleri ayrılır; beklerken PONG dışında istemci
  paketleri durur. Quest/craft çantasında geçici eşya görünmez.
- DB core aynı SQL_PLAYER FIFO'daki önceki cache kayıtlarını flush eder.
  Tek transaction, Malzeme Deposu ile ortak hesap kilidini alır ve tam satırı
  `account_storage_item` ile `item` arasında taşır. Kaynak satırı FOR UPDATE
  kilitlenir. Insert/delete ve receipt değişimleri affected rows ile doğrulanır.
- Depoya giriş ve çıkış ownership_revision'ı artırır; eski ekonomik revision
  rezervasyonları geçersiz kalır. Game normal save bu DB-only sütunu korur.
- Depoda tutulan ID için item INSERT/UPDATE/REPLACE trigger'la reddedilir.
  Eski cache SQL'siz çıkarılır. Strict peer/descriptor/hesap oturumu ve transfer
  fence'i geç SAVE/DESTROY'ı engeller. Item ID yüksek su seviyesi, flag OFF'ta
  da vault ve operation tablosunu kapsar.
- 16 byte sunucu nonce'ı ve hesap anahtarı aynı intent'i tek kez uygular.
  Journal tam immutable receipt saklar; retry sonradan değiştirilmiş/silinmiş
  canlı eşyadan veri okumaz, tekrar teslim veya nitelik üzerine yazma yapmaz.
- Kesin ret eski eşyayı eski hücrelerine geri koyar. Çekilen eşya DB onayından
  önce game'de oluşturulmaz. Belirsiz sonuç/kopma/10 saniye timeout tahmini iade
  yapmaz: karakter kapanır, relog kalıcı SQL'yi yükler. Pencere kapanması işlem
  iptali değildir.

Çekme yalnız server'ın hesap listesinde gördüğü ID'den yapılır; client vnum,
adet, bonus veya socket veremez. Listeler 40+1 satırlı seek cursor kullanır;
180 satır ve 2 saniyede 64 istek game sınırı vardır. DB hesap/listeleri sınırlı;
game ana thread'inde senkron SQL yoktur. Proto kataloğu DB startup'ta kurulur;
katalog değişikliği için bakım ve restart gerekir.

## Flag, protokol ve deployment

`ENABLE_ACCOUNT_STORAGE` varsayılan OFF; ON için `ENABLE_MATERIAL_STORAGE`,
`ENABLE_INVENTORY_OVERHAUL` ve server player-save session guard gerekir.
CG 0x0330 / GC 0x0331 / GD 0x90E1 / DG 0xA0E1. Request 19, GD request 48,
row 48, GC/DG result 1986 byte; header/length/enum/sayfa/signed attribute ve
uint32 socket sınırları doğrulanır. Chat command yoktur.

SETUP account capability byte'ı OFF'ta da bulunur. Game/auth/db/istemci aynı
header ve flag'lerle birlikte dağıtılır; uyuşmazlık bağlantıyı kapatır. #30'un
recovery oturum protokolü yeniden kullanılır; bekleyen iki depo transferi de
DB kopmasında kapatılır ve SETUP recovery listesine alınmaz.

Yedek doğrulanıp bütün game/auth/db yazarları kapatılır. 001–009 sonrası byte
eş kopyalı `010_account_storage.sql`, dört sayfa layout'uyla uygulanır. Migration
eşya taşımaz veya feature açmaz. Table postfix ON'da desteklenmez. Flag OFF'a
bakımda dönülebilir; vault/journal/trigger silinmez. Depodaki eşyalar OFF'ta
görünmez fakat saklanır; geri çıkarmadan tablo/drop veya iki sayfaya dönüş
güvenli rollback değildir. Karışık binary veya canlı SQL dış yazarı desteklenmez.

## Testler ve elle kabul

`tools/tests/account_storage/` production transfer/SaveSingleItem,
reservation, save-result/SETUP, signed SQL-row parser ve gerçek UI sınıfını
fake transport/widgets ile doğrular. `tools/ci/check_account_storage.py`
yalnız boş izole MariaDB üzerinde çalışır: orijinal ID, tüm SQL socket'leri,
negatif attribute, immutable retry, aynı hesabın iki karakteriyle gerçek
yarış, eski INSERT/REPLACE, çok hücreli/dolu depo, sahiplik ve hata sonrası
tam InnoDB rollback. Fixture testleri gerçek oyuncu oturumu yerine geçmez.

- [ ] Gerçek veri kopyasında her item ID/adet/altı socket/yedi attr/revision karşılaştırması.
- [ ] İki karakter/kanal, aynı anda yatır/çek; iki depo ve normal safebox/pazar/quest etkileşimi.
- [ ] Transfer/COMMIT cevabında kopma, timeout, DB restart, eski SAVE ve relog.
- [ ] Çok hücreli eşya, sayfa sınırı, dolu çanta/depo, kategori ve quickslot.
- [ ] Antiflag, timer/unique/quest/pet, sahiplik ve geçersiz/tekrar paket retleri.
- [ ] Tooltip, tam yığın, aynı vnum farklı eşyalar, bütün sayfalarda arama ve dar ekran.
- [ ] `_start_server.bat`, syserr, flag OFF ve SETUP uyuşmazlığı.

Canlı dağıtım/feature açılması yapılmaz; [KRİTİK] Claude review ve kullanıcı
merge kararı beklenir. Sonraki sıra Posta Kutusu → sıralama.
