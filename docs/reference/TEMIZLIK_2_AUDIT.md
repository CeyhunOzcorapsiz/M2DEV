# Temizlik-2 — kaldırma ve uyumluluk envanteri

Taban: `origin/main` `fab78dce`, #22 merge sonrası. Kapsam: Revizyon 01.
Bu belge bir oyun içi test veya dağıtım sonucu değildir.

## Piyango

- #23 sonrası Claude bulgusu düzeltmesi: `char_item.cpp` etkinlik dedektöründe
  eski 50001 girdisi sıfır vnum ile ödülsüz sonuçtur. İlk tablodaki %10 pay
  korunur; sonraki ödüllerin mutlak olasılıkları değişmez. Ödülsüz sonuç da
  normal tüketim yoluna ulaşır; bedava yeniden deneme ve SQL/ödül üretimi yoktur.
  Native regresyon, her tablo için 1–100 zarın tümünü ve tüketimi sınar.
- `item_manager.cpp`: `lotto_drop`, `lotto.txt` üreticileri ve SQL çıkarıldı.
- `questlua_pc.cpp`: eski `pc.give_lotto` SQL veya ödül vermez, açık Lua hatası
  üretir. Dağıtılan quest kaynaklarında çağıran yoktur. Özel/eski derlenmiş
  `object/` dosyaları deployment öncesinde ayrıca taranmalıdır.
- `db.cpp`: QID_LOTTO ödül callback'i çıkarıldı. `db.h` enum değeri ve ortak
  ITEM_LOTTERY tipi sayısal yerlerini korur; sonraki değerler kaymaz.

## Evlilik ve düğün

- Game `marriage.*`, `wedding.*`, `questlua_marriage.cpp`; DB `Marriage.*`
  çıkarıldı. CMake glob listesi yeniden configure edilerek doğrulandı.
- DB açılışı, peer setup, periyodik update ve GD evlilik/düğün talepleri artık
  yönetici/SQL çağırmaz. Eski GD talepleri reddedilip loglanır.
- Game DG evlilik/düğün handler kayıtları ve fonksiyonları çıkarıldı.
- Karakter save/login/logout/P2P, savaş/EXP/crit/penetration/defense bonusları,
  ülke değiştirme engeli, partner/wedding-map üyeleri ve GM break_marriage
  komutu kaldırıldı. Emotion için karşılıklı izin kontrolü devam eder;
  evlilikten gelen izin istisnası çıkarıldı.
- 70302 kullanımı SP harcamadan reddedilir. 71069–71074 ekipmanları yeni
  takılamaz; sahip olunan item satırları ve proto tanımları korunur.
- `pc.is_engaged`, `pc.is_married`, `pc.is_engaged_or_married` salt okunur
  uyumluluk girişleri `false` döner. `marriage` Lua tablosu kayıt edilmez.
- `marriage_manage.quest` ve manifest kaydı kaldırıldı. Gerçek pre-Lua görev
  kapısı, eski derlenmiş `marriage_manage` görevini flag ile yeniden açma
  girişimini de engeller; biyolog ON/OFF testleri bunu doğrular.
- İstemci `lover_*` chat command kayıtları ve tüketicileri kaldırıldı.
  Ortak GC/GD/DG packet struct/header ve premium enum numaraları değiştirilmedi.
  Pasif eski istemci GC görüntüleme girişleri wire uyumluluğu için korunur;
  yeni server bu paketleri üretmez. Eski/yeni game/db karışık sürüm desteklenmez.

## Monark ve DB verisi

Monarkın game/DB kaynaklarında çalışan üreticisi bulunmadı; baseline'daki
`monarch`, `monarch_candidacy`, `monarch_election` tabloları envantere alındı.
Baseline veya 001–006 migration'ları değiştirilmedi.

007, beş aktif tabloyu `retired_007_*` adlarına taşır; account premium sütunu
`retired_007_marriage_fast_expire` olarak korunur. Auth SELECT'te aynı sıradaki
premium alanı sıfırdır; paket/sonraki sütun indeksleri kaymaz. Item, player,
yang veya ödül satırı silinmez. CI fixture'ı evlilik/piyango/monark kayıtları,
account tarihi, oyuncu yang'ı ve vnum 2 sahipliğini önce/sonra karşılaştırır;
rollback ve tekrar uygulama aynı veriyi korumalıdır.

DDL işlemleri transaction değildir. Tabloların RENAME'i başarılı olup sütun
adımı başarısız olursa sunucuları açmayın: schema durumunu kontrol edip sütun
adımını tamamlayın veya tabloları geri adlandırın. Migration'ı körlemesine tekrar
çalıştırmayın. Arşiv adı çakışırsa var olan arşiv üzerine yazılmaz.

## Dil yolları ve dinamik tüketiciler

- TR/EN için Avrupa gameplay yolu sabit: Europe/WorldEdition true; diğer eski
  bölgesel kontroller false. `LC_Is*`/yerel enum altyapısı game kaynaklarından
  çıkarıldı. İsim, login, item, savaş, skill, party, guild, quest, shop ve harita
  yolları mevcut TR/EN kurallarını korur; ülkeye özel diğer yollar çıkarılır.
- `LocaleService_Init` yalnız english/turkey kabul eder. latin1/latin5, quest/
  map/string yolları, alphabet isim kontrolü, eski twobyte callback ve PK
  seviyesi korunur. Yeni gameplay veya PvP özelliği eklenmez.
- İstemci LoadConfig yalnız en/tr; geçersiz/eski/path içeren değer en olur.
  Selector aynı iki dili sunar. RTL false; eski Arabic titlebar yolları ortak
  mevcut ETC kaynaklarına taşındı.
- DumpProto'nun dinamik `*_names_*.txt` taraması en/tr dışında çıktı üretmez.
  Dağıtıcı eski build klasöründe kalan dil çıktısını yeniden kopyalamaz.
- PackMaker `locale/` altından en/tr/common dışındaki dosyaları pakete almaz.
  Gerçek araçlar, en/tr/common yanında ae/de/cz fixture'larıyla test edildi.
- Kesin 1503 dosyalık kaldırma listesi: [temizlik2-removed-locales.json](temizlik2-removed-locales.json).
  SHA256: `e998aed0109b1c9a25191d086b8612e9ecd21af488da3d669c60c09d1c7b46d3`.
  Yalnız Git'te takip edilen dosyalar kaldırıldı; kullanıcı dosyaları ve boş
  klasörler silinmedi. TR/EN/common korunur. Kaynaklar main geçmişinden geri alınır.
- UI test manifestleri kaldırılan Arabic layout'larına bağlı kalmayacak şekilde
  güncellendi: 27 sistem, 4 envanter, 9 HUD layout'u test edilir.

## Item proto kararı — oyuncu verisini koruma

`ITEM_NONE` tek başına çöp kanıtı değildir: taş/kitap/tüketilebilir aralıkların
dinamik tüketicileri vardır. `vnum 2 / By TMP4` adaydır; çalışan hedef DB'nin
envanter, depo/mall, offline_shop_item, item_award ve özel görev/drop/refine/shop
verilerindeki sahiplik taraması yapılmadan tanımı veya item satırı silinmez.
50001, 70301/70302 ve 71069–71074 de mevcut oyuncu eşyalarının çözümlenebilmesi
için korunur. Bu PR item_proto.txt ve item_names en/tr/default'ı değiştirmez.
Proto satırı temizliği ve hedef DB sahiplik kanıtı açık faz kabul maddesidir;
Temizlik-2'nin tamamı henüz tamamlandı sayılmaz. K1 lansman sıfır kurulum kararı
bu PR'da mevcut yerel DB'yi silme veya tüm ITEM_NONE satırlarını temizleme izni
olarak kullanılmaz.

## Deployment ve açık canlı kontroller

1. Review/CI sonrası oyuncuları kapatın; tüm auth/game/db süreçlerini durdurun.
   DB ve eski binary/root/locale/quest setini yedekleyip geri yüklemeyi doğrulayın.
2. 007'yi sırada bir kez uygulayın; arşiv satırlarını ve account sütununu kontrol edin.
3. Aynı revizyonun game/db/auth, temiz qc çıktısı ve yeniden üretilmiş root/locale
   paketlerini birlikte dağıtın. Eski object/bytecode girdileri kalmasın.
4. TR/EN yeni/mevcut karakter giriş, harita yükleme, eşya adları, görev/NPC,
   kanal değişimi, relog ve yeniden başlatma; evlilik/piyango tekrar etkinleştirme
   negatif testlerini yapın. `_start_server.bat` ve syserr kontrolü açık kalır.
5. Rollback offline: beş retired_007 tablo adını geri çevirin, account sütununu
   marriage_fast_expire yapın ve yedeklenmiş sürüm setini birlikte geri dağıtın.

Yerel kuruluma migration veya binary dağıtımı bu çalışma sırasında yapılmadı.
Sonraki Ayarlar → Envanter → Mühür Kasası → Mühür motoru paketleri ancak bu
fazın açık kabul maddeleri, Claude review'ı ve merge kapısı tamamlanınca ilerler.
