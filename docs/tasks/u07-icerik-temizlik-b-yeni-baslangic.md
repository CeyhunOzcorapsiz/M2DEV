# U07 — Bağlı başlangıç seti ve hesap başına destek

## Kapsam ve kabul

`ENABLE_STARTER_FLOW` varsayılan kapalıdır; açılması Malzeme Deposu ve Mühür Kasası flag'lerini gerektirir. Kapalıyken eski başlangıç kutusu akışı korunur, yeni rehber tetiklenmez. 018 migration mevcut hesapları ödülden, mevcut karakterleri yeni rehberden emekli eder. #81'in eski görevleri kaldırması bu paketin kapsamında değildir.

- Yeni hesabın ilk uygun karakterinin soğuk yüklenmesinde 700.000 Yang ve hesaba 150 mühür tozu tek InnoDB işleminde yazılır. Toz doğrudan Malzeme Deposuna gider. Alt karakter, silip yeniden açma ve eşzamanlı giriş ikinci ödeme oluşturmaz. Ödeme, rehberin iki ayrı adımına bölünmez.
- DB core işlemi tamamlamadan karakter yüklenmez. SQL/etkilenen satır hatası işlemi geri alır; game thread'de SQL çalışmaz. Ödül mevcut çevrimiçi/cache bakiyeye dışarıdan yazılmaz. Tablo postfix'i kullanılan kurulumlar güvenli biçimde reddedilir.
- Ayrılmış bağlı vnum'lar normal prototipleri değiştirmez. Takas, satış, pazar, depo, yere bırakma, PK drop ve mühür arındırma kapalıdır; refine hedefi/fiyat sıfırdır. Ekipman vnum'ları WORD sınırındadır. At kitabı grade-2 çağırma olayını, dönüş parşömeni mevcut ışınlanma kontrollerini kullanır.
- Rehber alt sınıf seçimini ister; 4 sınıf × 2 alt sınıf için uygun bağlı çekirdeği Mühür Kasasına verir. Beş köpek avı sonrasında zindan akışını tanıtır. Eski 30178 Glyph Stone'un zindan anahtarı olduğu iddiası kaldırıldı; bu rehber işleyen bir zindan bileti vermiyor.
- Dolu çantada yeni kit verilmez; güvenli eşya API'si item'ı yere düşürmez. Kit tek DB transaction değildir: süreç çökmesi/prototip hatasında kısmi kit destek müdahalesi gerektirebilir. Bağlı kitler karakter başınadır; para/toz hesap başınadır.

## Deployment

Yazarları (game/auth/db) durdur, yedeği doğrula, sırayla migration 018'i uygula. İki SQL kopyası byte olarak aynıdır. Sunucuyu flag'lerle derle; kanonik TXT prototipleri, görevler ve istemci prototip/isim/icon paketlerini birlikte üretip dağıt. TXT eklemek istemcinin binary item_proto paketini kendiliğinden güncellemez. Canlıya uygulanmadı. Geri dönüşte yazıcılar kapalıyken doğrulanmış yedek gerekir; migration geri alınırken verilmiş yang/toz ayrıca uzlaştırılmalıdır.

## Otomatik doğrulama

- Gerçek prototip verisinden 34 bağlı varyant, antiflag/fiyat/refine/WORD ve sekiz alt sınıf çekirdeği kontrolü.
- Gerçek MariaDB üzerinde hesap/alt/silme tekrarı, iki bağlantılı yarış, yabancı karakter ve gold/material yazım hatalarında rollback.
- Yerel görev derlemesi; Linux CI game/db ve MariaDB 10.11/11.8.

## Elle test — henüz çalıştırılmadı

- [ ] Flag kapalı eski kutu; flag açık yeni hesapta ilk ve ikinci karakter girişi.
- [ ] Dolu çanta/kasa; geçersiz prototip ve relog/kanal değişimi.
- [ ] Dört sınıf/iki alt sınıfta çekirdek takma ve etkisi.
- [ ] Takas, NPC/pazar satışı, hesap deposu, posta, yere bırakma ve arındırmanın reddi.
- [ ] Ekipman görünümü, iksirler, ok, at kitabı ve dönüş parşömeni.
- [ ] Sunucu açılışı/syserr, istemci proto pack yüklemesi ve rehber baştan sona.

Oyun içinde doğrulanmadı. Faz U07, güncel head üzerinde Claude faz sonu review'ı bekliyor.

## #85 ikinci review düzeltmesi

İstemci `locale/en/item_proto` ve `locale/tr/item_proto`, gerçek DumpProto ile yeniden üretildi: her biri 6041 kayıt, 236 bayt stride; 60064–60089 ve sekiz 1205000..1205140 çekirdeği DumpProto girdisinde doğrulandı. Yalnız item_proto dağıtıldı; mob_proto yalnız ignored build ara çıktısıdır. Yeniden üretim: `tools/starter/build_client_proto.py --dump <DumpProto.exe>`.

Ödüle uygun olmayan ilk yükleme (GM/import seviyesi, oyun süresi, yabancı/eksik karakter veya yang tavanı) account ledger'a sıfır ödülle kaydedilir ve `SELECT 0` döner; `PLAYER_LOAD_FAILED` oluşturmaz. Sonraki giriş veya uygun alt karakter de ödeme yapmaz. Gerçek SQL hatası/taşması handler'da tüm ödülü geri alır ve DB hata sonucunu korur. 018 henüz main'e uygulanmadığı için aynı yeni migration ve byte-eş deploy kopyası review kapsamında güncellendi.

Yerel izole MariaDB testi: uygun ödeme, alt/silme tekrarı, iki bağlantılı yarış, GM seviyesi/önceki oyun süresi/yang tavanında başarılı ödülsüz yanıt, yabancı/NULL karakter, gerçek SQL hata enjeksiyonu, material overflow rollback ve retry geçti. Oyun içi giriş/tooltip/takma doğrulaması henüz yapılmadı.
