# Rokin2 — Unity, PvE içerik temizliği ve oynanabilir ürün planı

Tarih: 15 Ekim 2026. Durum: uygulama ve mimari review için hazırlanmış plan;
teslim edilmiş oyun özellikleri listesi değildir.

---

## 1. Kullanıcı kararı ve kapsam

Hedef: Metin2 hissini koruyan, Nihor/Celestial türü build derinliğinden esinlenen,
özgün ve uzun ömürlü PvE özel sunucu. "PvP sunucu" özel sunucu anlamındadır;
oyuncular arası savaş, arena ve turnuva kapsam dışıdır.

Unity hedef istemcidir. Önce mevcut C++ sunucuyla çalışan küçük oyun dilimi kanıtlanır;
sonra PC, Android ve web istemcisi genişletilir. iOS doğrulaması uygun cihaz ve Apple
derleme ortamı gerektirir. Mevcut sunucu, ekonomi ve kayıt sistemi otomatik olarak
yeniden yazılmaz. Eski istemci karşılaştırma ve hata teşhisi için geçici olarak korunur.

Bu karar eski istemciye kapsamlı yeni görsel yatırım sırasını değiştirir. Güvenlik,
veri kaybı, giriş engelleri ve test erişimi düzeltmeleri devam eder. Login'de yalnız
kullanıcı adı hatırlanır; şifre dosyaya yazılmaz. Önceki K kararları, kısa zindanlar,
özgünlük ve güç satmama ilkeleri korunur.

---

## 2. İncelenen durum ve kanıt sınırı

- `m2dev-server/share/locale/english/quest/locale_list`: 229 boş/yorum olmayan satır.
  Bu sayı çalışan benzersiz görev sayısı değildir. Eski mevsim etkinlikleri,
  dragon_soul görevleri, arena_manager ve test görevleri listede bulunuyor.
- Temizlik-2 bazı eski sistemleri emekliye ayırmış; bütün görev/NPC/harita dünyasının
  sadeleştirildiği anlamına gelmiyor. `docs/reference/TEMIZLIK_2_AUDIT.md` tekrar
  uygulanmayacak.
- `m2dev-server-src/src/game/emblem_engine.cpp`, `char_battle.cpp`, `char_skill.cpp`:
  gerçek savaş bağlantıları mevcut. Bütün ekollerin gerçek istemciyle kabul edildiği
  kanıtı yok.
- `m2dev-client/assets/root/uimodernsettings.py`,
  `m2dev-client-src/src/UserInterface/PythonSystemModule.cpp`,
  `PythonBackground.cpp`: gölge/sis gibi ayarlar için native bağlantılar var.
  "Bütün ayarlar sahte" sonucu çıkarılamaz; renderer tüketimi ve kalıcılık ayrı
  ölçülecek.
- `docs/TEST_GUIDE.md` test item'larını ve açık canlı senaryoları veriyor; tek tık,
  yalıtılmış test alanı sağlamıyor.
- #76 bütçe rezervasyonu PR'ı araştırma sırasında açık. Bu plan bağımsız doküman
  PR'ıdır; #76 kodu bu PR'a taşınmaz.
- Unity Editor standart kurulum yollarında bulunamadı. Özel kurulum yolu ayrıca
  doğrulanmalı; Unity derlemesi yapılmış sayılmaz.

---

## 3. Araştırma: standart yerine ürün ölçütleri

Özel sunucular için bağlayıcı tek bir içerik standardı yok. Rakipte bulunan her sistem
bizde bulunmak zorunda değil. Örneklerden alınacak hedefler: okunabilir ilerleme, hızlı
erişim, anlaşılır zindan gereksinimleri, build çeşitliliği, içerik sürekliliği ve çok dil.

| Kaynak | Doğrulanabilen gözlem | Bizim kararımız |
|---|---|---|
| [Nihor topluluk rehberi](https://www.nihor2.com/) | Portal/ilerleme odağı; skilltree, loot analyzer ve EXP araçları listeleniyor. Topluluk sitesidir, resmi sunucu beyanı değildir. | Build ve ganimet bilgisini oyunda göster; rakip isim/sayı/etkilerini kopyalama. |
| [Celestial topluluk araçları](https://cw.xnojustice.dev/) | Sayfanın metin içeriği bu araştırmada çıkarılamadı. | Ayrıntılı mekanik iddiası kurma; mevcut yerel referansları kanıt seviyeleriyle kullan. |
| [Rodnia duyuruları](https://rodnia.to/?page=55) | Zindan penceresinde limit/element/giriş bilgileri ve wiki iyileştirmeleri yayımlanmış. | Zindan kartı giriş, süre, zorluk, önerilen build ve ödül kaynağını açıklasın. |
| [Origins2](https://origins2.global/download) | İndirilebilir istemci ve çok dil seçenekleri sunuluyor. | TR/EN altyapısını çeviri anahtarlarıyla kur; sonradan dil eklenmesini kod değişikliğine bağlama. |
| [Unity platformları](https://unity.com/features/multiplatform) | Masaüstü, mobil ve web hedefleri var. | Tek istemci projesi, platforma uygun kontrol ve kalite profilleri. |
| [Unity web ağı](https://docs.unity3d.com/6000.0/Documentation/Manual/webgl-networking.html) | Tarayıcı doğrudan TCP/UDP socket erişimi sağlamaz. | Web için WSS bağlantı uyarlaması; mevcut oyun paketleri doğrudan tarayıcı socket'i sayılmaz. |
| [Unity sürüm desteği](https://unity.com/releases/unity-6/support) | LTS ve desteklenen güncelleme sürümleri ayrılıyor. | Kurulumda desteklenen Unity 6 LTS patch'i ve paket sürümleri sabitlenir; otomatik sürüm yükseltme yok. |

Rakip oyuncu sayıları, performansı ve kullandıkları oyun motorları bu kaynaklarla
doğrulanmış değildir. Yeni mekanik ad/etki/aralıkları için Nihor veritabanı özgünlük
kontrolü uygulama PR'ında ayrıca yapılır.

---

## 4. Eski içeriği temizleme yöntemi

İlk manifest taraması: [229 satırlık görev envanteri](LEGACY_QUEST_TRIAGE_2026-10-15.csv).
Dosya adına göre ön eleme: 17 eski etkinlik, 4 PvP bağlantılı, 5 Dragon Soul, 2 test
adayı; 201 kayıt bağımlılık incelemesinde. Her kaynak dosyası bulundu. Bu sınıflama
çağrı grafiği ve canlı DB incelemesi yerine geçmez; hiçbir kayıt henüz silme onayı
almış sayılmaz.

Her kayıt için makine okunur envanter: dosya, quest/state, NPC/item/mob vnum, harita,
tetikleyici, ödül, shop/drop/refine bağlantısı, aktif derleme manifesti, dinamik Lua
çağrısı, oyuncu verisi, karar, yerine geçen sistem ve test kanıtı.

| Grup | İlk karar | Kaldırmadan önce gereken |
|---|---|---|
| Arena, düello, lonca savaşı girişleri | Oyuncu yüzeyinden kaldırma adayı | PvE parti/lonca işlevlerinden ve ortak haritalardan ayrıştırma |
| Eski bayram/kostüm/kutu etkinlikleri | Emekliye ayırma adayı | Drop, takvim, shop, quest item ve ödül ekonomisi taraması |
| Dragon Soul görev ve NPC menüleri | Mühür Kasası ile çelişen yüzeyi kaldır | Kasa hâlâ eski envanter altyapısını kullanabilir; taşıyıcı kodu körlemesine silme |
| Eski biyolog/av/teslim görevleri | Yeni ilerleme akışına göre değiştir | Kalıcı stat ödülleri, görev bayrakları ve mevcut karakter etkisi |
| Balıkçılık/maden/yan uğraşlar | Kullanım ve ekonomi kararına kadar beklet | Materyal kaynakları ve mevcut sözleşmelerin bağımlılıkları |
| Demirci/depo/pazar/pet/binek/giriş NPC'leri | İşlevi koru, gerekirse tek merkezde birleştir | Yeni arayüzden aynı sunucu doğrulamasına ulaşılması |
| Uzun resmi zindan görevleri | K17 kısa akışa dönüştür | Giriş/çıkış, parti, reset, boss, drop ve Hatıra entegrasyonu |
| Yerel test görevleri | Geliştirme manifestine taşı | Üretim manifestinde bulunmadığını doğrula |

**Uygulama sırası:** envanter → erişim/üretici kapatma → alternatif akış → DB
kopyasında dönüşüm → paket/quest derleme → eski handler temizliği → kullanılmayan
asset silme.

**Kısıtlamalar:**
- Kullanılan eşya vnum'u yeniden kullanılmaz.
- Sahip olunan eşyalar ve görev ödülleri gerekçesiz silinmez.
- Migration uygulandıktan sonra değiştirilmez; iki SQL kopyası byte eşit olur.
- Kaldırılan görevlerin eski derlenmiş `object` handler'ları dağıtımdan da temizlenir;
  yalnız locale_list düzenlemek yeterli değildir.

---

## 5. Hedef mimari

```text
Unity PC / Android / iOS / Web
  → platforma uygun bağlantı + oturum
  → sürümlü protokol / gerekiyorsa WSS–oyun bağlantı adaptörü
  → mevcut yetkili C++ game sunucusu
  → DB core ve doğrulanmış kalıcı işlemler
```

- Unity sunucunun hasar/ödül/eşya kararını gösterir; istemci bu kararları üretmez.
- Protokol şeması C++ ve C# için boyut, endian, enum ve flag uyum testleri üretir.
  İlk dilimde mevcut auth/login, karakter, hareket, görünür varlıklar, saldırı,
  mühür ve envanter paketleri kapsanır.
- WSS adaptörü oturum bağlama, paket sınırı, boyut limiti, rate limit, zaman aşımı
  ve bağlantı kapatma davranışına sahip olur. Genel TCP tüneli açılmaz; kimlik
  bilgileri loglanmaz.
- Hareket kestirimi ve sunucu düzeltmesi ayrı katmandır; görsel hit-stop oyun saatini
  veya paket zamanını durdurmaz.
- Veriler: sabit item/skill/seal kimlikleri, sürümlü içerik kataloğu, yerelleştirme
  anahtarları. UI açıklaması ile sunucu etkisi aynı doğrulanmış tanımdan beslenir.
- Asset dönüşümü: model/iskelet/animasyon, harita çarpışması, doku/materyal, efekt
  ve ses için kaynak → dönüştürülmüş asset → Unity import manifesti. Lisansı ve
  kaynağı belirsiz rakip asset'i alınmaz.
- İlk render hedefi URP; efekt havuzu, LOD, instancing ve harita parça yükleme
  prototipte ölçülür. Unity'ye geçiş otomatik ölçeklenebilir MMO garantisi sayılmaz.
- Eski istemciyle özellik eşitliği tablosu tutulur. Eşitlik ve kabul tamamlanmadan
  eski istemci yayın hattı kaldırılmaz.

---

## 6. Seçilebilir arayüzler

Üç başlangıç düzeni:
- **Klasik** — Metin2 alışkanlığına yakın alt HUD
- **Sade** — Az çerçeve, açık savaş alanı
- **Dokunmatik** — Başparmak bölgeleri, büyük hedefler, uyarlanan menüler

Bunlar ayrı oyun mantığı veya üç ayrı uygulama değildir: ortak veri/eylem katmanı,
farklı yerleşim ve tema.

İlk açılışta canlı önizlemeli seçim; cihaz önerisi zorunlu değil. Ayarlardan her
zaman değiştirilebilir. Her düzende aynı envanter, mühür, görev, parti ve
erişilebilirlik işlevleri bulunur.

Panel taşıma, ölçek, yazı boyutu, saydamlık, sabitleme ve sıfırlama desteklenir.
Profil sürümlenir, bozuk dosya güvenli varsayılana döner; şifre içermez.

**Kabul:** tema değişiminde pencere/slot seçimi ve sunucu durumu korunur; ekran dışında
panel kalmaz; TR/EN taşma testi; klavye/gamepad/dokunmatik gezinme; ultrawide, pencere
modu ve telefon safe-area. Önizleme görüntüsünün yanında gerçek etkileşim testi zorunludur.

---

## 7. Gerçek grafik ve kontrol ayarları

Her ayar için iz: UI kontrolü → doğrulama → kalıcı profil → motor API'si →
görsel/ölçülebilir çıktı → yeniden başlatma sonrası durum. Backend yoksa kontrol
gizlenir veya desteklenmiyor açıklaması gösterilir; çalışan düğme gibi sunulmaz.

| Ayar | Gerçek uygulama | Kabul kanıtı |
|---|---|---|
| Çözünürlük/pencere/monitör | Platform ekran API'si, desteklenen mod listesi | Uygula/geri al; hatalı modda güvenli dönüş; web kısıtı açık |
| Render ölçeği/kalite | Render pipeline ölçeği ve kalite asset'i | Aynı sahnede görüntü ve GPU süre farkı |
| Gölge/mesafe/LOD | Gölge atlası, cascade, culling ve LOD | Kamera sabit A/B kayıt; kaybolan kritik hedef olmaması |
| Doku kalitesi | Platform sıkıştırma ve mip/streaming bütçesi | Bellek ölçümü ve harita geçişi |
| Kendi/parti/diğer efektleri | Kaynak sınıfına göre efekt bütçesi | Boss tehlike işaretleri her profilde görünür |
| FPS/VSync | Desteklenen hedef FPS ve VSync | Frame-time kaydı; web ve mobil sınırları doğru anlatılır |
| Kamera sarsıntısı/hit-stop | Yalnız görsel katman | Hareket/saldırı zamanlaması aynı; azaltılmış hareket çalışır |
| Hasar sayıları | Birleştirme, yoğunluk ve boyut | Gerçek sunucu olayından üretim; hasar hesabı değişmez |
| Ses | Ayrı mixer grupları | Ana/müzik/efekt/UI sesleri bağımsız değişir |
| UI ölçeği/kontrast | Ortak UI profil sistemi | Taşma, odak ve dokunma hedefi testi |

Ölçümler aynı build, sahne, kamera ve cihazda yapılır: p50/p95/p99 frame-time,
RAM/VRAM, yükleme süresi, ağ trafiği. İlk hedefler PC 60 FPS, orta sınıf mobil
30 FPS; cihazlar belirlenip ölçülmeden başarı iddiası yok. Web için ayrı
indirme/ilk oynanabilir süre ve bellek bütçesi belirlenir.

---

## 8. GM test alanı — ilk oynanabilir teslim

Yeni harita çizimini beklemeden mevcut uygun haritanın doğrulanmış özel instance'ı
kullanılacak. Harita ID'si, koordinatı ve mob vnum'u mevcut index/proto/çarpışmadan
doğrulanmadan yazılmayacak. Sonradan özgün test zindanına dönüştürülebilir.

### Giriş
- Yalnız yerel geliştirme ortamı
- `ENABLE_DEV_TEST_LAB` kapalı varsayılan
- Sunucu tarafında GM yetkisi
- Tipli CG/GC paneli; yeni chat command yok

### Bölümler
1. Tek hedef kukla
2. Küçük mob grubu
3. Metin taşı
4. Boss ve tehlike işareti
5. Kısa üç aşamalı zindan
6. Efekt/animasyon önizleme köşesi

### Panel
- Sınıf/alt sınıfına uygun mevcut mühür seti, damga/yazıt, yemin ve yoldaş rolü
- +0/+5 kıyas; bilinen katalog kimlikleri
- "Rün" adı önce güncel sistemle eşleştirilir; eski iptal edilmiş rün sistemi sırf
  test için diriltilmez

### Önce/sonra
- Tetiklenen etki, isabet sayısı, kaynak, cooldown, hasar ve bağışıklık olayları görünür
- Gerçek server motoru kullanılır; sahte istemci hasarı üretilmez

### Sıfırla
- Mob/alan/proc kaynaklarını temizle, test senaryosunu baştan kur
- Serbest sonsuz spawn yok; sayı ve süre üst sınırı

### Ekonomi yalıtımı
- En güvenli yalıtım ayrı yerel test DB kopyasıdır
- Test item'ları üretim ekonomisine aktarılmaz; pazar/posta/takas kapıları kapalıdır
- Normal karakterin eşyaları silinmez

### Işınlama
- Mevcut GM adı `common.gmlist` ve `player.player` üzerinden yalnız gerekli alanlarla
  bulunur
- Birden fazla uygun karakter varsa seçilir
- Online karakter DB koordinatı değiştirilmez; server warp kullanılır
- Offline yazma gerekiyorsa önce yedek ve eski konum kaydı; çıkışta güvenli dönüş

### Güvenlik
- Relog/ölüm/kopma durumunda private-map dışına güvenli dönüş; test alanı ve geçici
  durum sızıntısı yok
- GM olmayan hesabın paket göndererek test alanına erişmesi reddedilmeli

---

## 9. PR sırası ve bağımlılıklar

Her satır ayrı iş dilimidir; geniş satırlar küçük PR'lara bölünür. Her PR güncel
main tabanlıdır; bağımlı PR önceki merge edilmeden açılmaz. Kod/DB/protokol işi
kritik inceleme alır.

| Sıra | Paket | Somut teslim ve kabul | Elle test |
|---|---|---|---|
| U00 | Bu plan + içerik envanteri | Kapsam, kaynaklar, riskler, görev listesi; hiçbir veri silinmez | Plan ile güncel kararların tutarlılığı |
| U01 | Mevcut güvenlik engelleri | #76 review/merge; açık veri kaybı bulgularının takibi | SQL hata/0 satır/relog; bedel ve bütçe kıyası |
| U02 | GM test alanı | Yukarıdaki istasyonlar, test kitleri, güvenli giriş/çıkış | İki ekol, boss, metin, zindan, relog ve yetkisiz hesap |
| U03 | İçerik temizliği A | Aktif quest/NPC/drop/shop grafiği; PvP ve eski etkinlik girişleri emekli | Yeni/eski karakter, görev menüsü, spawn/drop; stale handler kontrolü |
| U04 | Unity teknik dilimi | Giriş → hareket → mob → savaş → mühür → loot → relog | PC ve gerçek Android; paket hatası/kopma; web bağlantı denemesi |
| U05 | Ortak UI ve üç düzen | Canlı başlangıç seçimi, profil ve erişilebilirlik | Her düzende aynı uçtan uca oyun; telefon ve PC |
| U06 | Grafik/animasyon/efekt | Motorla bağlı ayar matrisi; model/animasyon dönüşümü | A/B sahne, boss okunabilirliği, frame-time ve termal test |
| U07 | İçerik temizliği B + yeni başlangıç | Merkez NPC işlevleri, kısa öğretici, ilk mühür ve ilk zindan | Yeni hesap ilk 30 dakika; boş menü/çıkmaz görev yok |
| U08 | Sistem eşitliği | Envanter/depolar/posta/zanaat/parti/dungeon/catalog Unity ekranları | Her özellik gerçek sunucu ve kayıtla; tekrar paket/dupe testleri |
| U09 | Kısa PvE içerik ve build dengesi | İki farklı build ile farklı çözülen içerik; hedefli ganimet | GM ayrıcalığı kapalı normal karakterle kazanım ve denge |
| U10 | Global hazırlık | Dil, CDN/patch, gözlemleme, backup/restore, yük testi | Artan eşzamanlı kullanıcı yükü; kötü ağ; kurtarma tatbikatı |

**Kısıtlamalar:**
- U04 geçmeden eski istemciye yeni büyük tema geliştirmesi yapılmaz.
- U04 başarısızsa hata, cihaz ve maliyet kanıtı yazılır; bütün sunucu yeniden yazımına
  otomatik geçilmez.
- Mobil/web hedefleri kullanıcıya çalışan build ile gösterilir.

---

## 10. Tamamlandı tanımı

Kodun derlenmesi, PR'ın merge edilmesi veya ekran görüntüsü tek başına tamamlanma
değildir. Her teslim için:
- Commit/build kimliği
- Etkin flag'ler
- Veri sürümü
- Gerçek cihaz
- Test senaryosu
- Beklenen/gerçek sonuç
- syserr/profiler kanıtı

saklanır.

**Durumlar:** planlandı → kodlandı → otomatik test geçti → canlı kabul geçti → yayınlandı.

Boş panel ve etkisiz ayar oyuncuya tamamlanmış özellik diye açılmaz.

### İlk dönüm noktası

Kullanıcı GM karakteriyle bir mühürü alır, açıklamasını anlar, takar, savaşta farkını
görür, kısa zindanı bitirir ve yeniden girişte kaydını korur. Unity dilimi aynı
senaryoyu PC ve telefonda tekrarlar.

---

## İlişkili dokümanlar

| Doküman | Yol |
|---|---|
| Vizyon | [docs/design/VISION.md](design/VISION.md) |
| Büyük Revizyon Kararları | [docs/design/OVERHAUL_DECISIONS.md](design/OVERHAUL_DECISIONS.md) |
| Büyük Revizyon Planı | [docs/design/OVERHAUL_PLAN.md](design/OVERHAUL_PLAN.md) |
| Temizlik-2 Envanteri | [docs/reference/TEMIZLIK_2_AUDIT.md](reference/TEMIZLIK_2_AUDIT.md) |
| Quest Envanteri | [LEGACY_QUEST_TRIAGE_2026-10-15.csv](LEGACY_QUEST_TRIAGE_2026-10-15.csv) |
| Test Rehberi | [docs/TEST_GUIDE.md](TEST_GUIDE.md) |
| Master Plan (eski) | [docs/MASTER_PLAN.md](MASTER_PLAN.md) |
| Görev sırası | [docs/tasks/](tasks/) |
