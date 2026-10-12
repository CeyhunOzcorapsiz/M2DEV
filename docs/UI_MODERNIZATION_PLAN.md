# M2DEV modern UI uygulama planı

Kullanıcı kapsamı: bütün oyun arayüzü, eşya deneyimi, zindan/boss ekranları ve
grafik ayarları. Bu ek çalışma PvE master planıyla birlikte yürür; yeni oyun
sistemlerinin sunucu doğrulamaları ve faz bağımlılıkları korunur.

## Görsel yön ve davranış

- Koyu grafit yüzeyler, mat altın ana işlem, okunabilir açık metin; tehlikeli
  işlemlerde kırmızı ve açık işlem adı. Bilgi yalnız renk ile anlatılmaz.
- Normal, hover, basılı, pasif ve seçili durumlar; tutarlı boşluklar ve hizalama.
- Eşya kimliği korunur. Önce slot çerçevesi, adet, kilit, efsun ve tooltip
  düzenlenir; tanınan ikonlar rastgele yeniden çizilmez.
- Ödül ve giriş koşulları gerçek sunucu verisinden gelir. Bekleme, boş liste,
  hata ve bağlantı kesilmesi ayrı durumlar olarak tasarlanır.
- Grafik ayarları yalnız gerçekten desteklenen motor seçeneklerini sunar.
  Uygula/geri al, yeniden başlatma bilgisi, mevcut ayarlara dönüş ve önizleme
  akışı ayrı kabul kriterleridir.
- AI görseli kavram çizimi veya UI illüstrasyonudur; 3D boss modeli, animasyon,
  hitbox veya oynanabilir zindan üretildiği anlamına gelmez.

## Uygulama sırası — her satır ayrı PR

| UI fazı | Uygulama | Kabul kriteri | Elle test |
|---|---|---|---|
| UI-00 | Ortak renk/doku altyapısı ve Ticaret Merkezi pilotu | Native buton olayları korunur; dört durum; flag kapalı eski görseller; pazar sekmeleri ve yazıları sığar | F11, iki sekme, Enter arama, hover/basılı, pencere sürükleme/kapatma, eski istemci |
| UI-01 | Envanter, ekipman, tooltip, eşya slotları | Adet/efsun/kilit bilgisi görünür; tooltip ekran kenarından taşmaz; sürükle-bırak ve ticaret korunur | Tek/çok hücreli eşya, yığın, efsun, soket, dolu çanta, farklı çözünürlük |
| UI-02 | HUD, hedef/boss canı, minimap, görev ve parti | Can/metin okunur; kısayollar çakışmaz; savaş uyarıları ana bilgiyi kapatmaz | Boss hedefi, yüksek can, durum etkileri, parti, görev, savaşta tooltip |
| UI-03 | Zindan rehberi ve boss günlüğü | Giriş seviyesi, bekleme, bilet, ödül ve kilit açıklanır; liste/filtre/boş/hata durumu; sunucu doğrulaması | Kilitli/açık zindan, eksik bilet, cooldown, parti girişi, kanal/relog |
| UI-04 | Grafik/ses/oyun ayarları | Desteklenen gölge/sis/kamera/ses seçenekleri; uygulama ve kalıcılık; düşük/orta/yüksek profilleri yalnız doğrulanan ayarları değiştirir | Uygula/iptal, tekrar açma, yeniden başlatma, düşük donanım, çözünürlük |
| UI-05 | Diğer sistemler ve ortak diyaloglar | Karakter, beceri, Paragon, mühür, loot, battlepass, NPC mağaza, depo, üretim, chat ve sosyal ekranlarda aynı bileşenler | Her ekranın temel işlemi, pasif/kilitli durum, locale, ESC, odak |
| UI-06 | Görsel paket, ölçek ve son QA | İkon/illüstrasyonların kaynak ve hedef ölçüleri kayıtlı; bütün ekranlar okunur; texture belleği/FPS karşılaştırılır | 1024×768, 1280×720, 1920×1080; uzun metin; alpha/kenar; performans |

## Araçların rolü

UI-00 main'e alındıktan sonraki bağımsız NAV-01:
[Sistem Merkezi görevi](tasks/ui-nav-01-system-hub.md). Arama, dört amaç grubu,
favoriler ve mevcut/planlı ekran ayrımı; mevcut envanter toolbar'ındaki MENU
düğmesinden açılır. Yeni gameplay/protokol değildir; UI-01–06 zinciri merge
sırasıyla ilerlemeye devam eder. Canlı render/pack kabulü henüz yapılmadı.

Figma: ortak renkler, bileşenler, durumlar ve ekran düzenleri.
Adobe: kavram çizimleri, düzenleme ve üretime uygun görsel hazırlığı.
Higgsfield: hesap planı izin verirse ikon/illüstrasyon ve tanıtım varyantları.
Native istemci: olaylar, font, texture yükleme, kısayollar ve gerçek oyun davranışı.

Figma: https://www.figma.com/design/XLMblh1xwk7IUgPO9gUxTm
Nesne kayıtları: `docs/design/figma-state.json`.
Token kaynağı: `docs/design/modern-ui-tokens.json`.
Buton dokuları: `tools/ui/generate_modern_buttons.py` ile yeniden üretilir.
Native font bu aşamada locale içindeki `Tahoma:12` olarak korunur. Figma'daki
Inter yalnız doku tablosunun açıklama fontudur; oyun fontu değiştirilmedi.

## UI-00 teslim durumu

Kod ve 48 TGA doku eklendi; pazar buton/panel pilotu `ENABLE_MODERN_UI` arkasında.
Figma'da 37 semantic değişken, 30 primitive değer ve 12 doku varyantı mevcut.
Canlı oyun görsel/etkileşim kontrolü henüz yapılmadı; bu belge tam UI yenilemesi
bitmiş anlamına gelmez. Sonraki fazların kutuları kanıt olmadan tamamlanmaz.
MSVC Release flag açık derleme ve iki Python flag modu kontrolü geçti; ayrıntılar
`docs/tasks/ui-00-modern-foundation.md` içindedir.

## 8 Ekim video incelemesi sonrası ek tasarım kapsamı

[Zaman damgalı analiz ve UI şartnamesi](design/NIHOR_VIDEO_ANALYSIS.md),
[DESIGN-01 görevleri](tasks/design-01-nihor-video-modernization.md) ile tamamlanır.
UI-00–06 kodları bütün bu kapsamın teslimi sayılmaz. İlk bağımsız NAV-01
salt okunur sistem araması/favori/amaç gruplarıdır; mevcut ekran ve flag fallback
korunur. Sonraki ekranlar ilgili gameplay fazının verisi ve review kapısıyla bağlanır.

- UI-01: arama, katmanlı tooltip, kaynak yolu ve güvenli karşılaştırma.
- UI-02: kaynak/telegraph önceliği, üç hedef sınırı ve sessiz Seans Özeti.
- UI-03: hedef materyalden içerik/koşul/rota; gerçek sunucu verisi.
- UI-04: ayar araması, değişim özeti, rollback, profil ve keybind çakışması.
- UI-05: Build Atölyesi, Yoldaş Merkezi, Görünüm Arşivi ve Yolculuk Panosu.
- UI-06: metin/hitbox ölçeği, TR/EN uzun metin, düşük efektte boss uyarısı,
  aynı sahnede frame süresi/texture RAM ölçümü. Ölçek native destek testinden önce açılmaz.

Tasarımdaki 28–32 px buton/14–16 px metin ve 100/125/150% ölçek prototip
hedefidir; mevcut 24 px/Tahoma:12 runtime bu belgeyle değişmez. Yeni ekran
durumları, dar ekran alternatifleri ve elle testler DESIGN-01 içinde yazılıdır.

## UI-01 teslim durumu

Envanter/ekipman/kostüm paneli, slot ve sekme dokuları ile ortak tooltip düzenlendi.
11 native TGA ve Figma doku geometrisi tablosu eklendi. Slot ID ve koordinatları
koruma, UI yükleyicisi, RTL kapatma konumu ve tooltip kontrolleri iki Python flag
modunda geçti; MSVC Release artımlı derleme başarılı. Canlı oyun testleri ve review
bekliyor. Ayrıntılar `docs/tasks/ui-01-inventory-tooltip.md` içindedir.

## UI-02 teslim durumu

HUD HP/SP/ST dokuları, quickslot/atlas/görev panelleri, minimap çerçevesi ve parti
can çubuğu ortak görsel yöne geçirildi. Hedef can yüzdesi ayrı satırda gösterilir;
uzun hedef/parti isimlerinin tam verisi korunur. Altı yeni TGA ve Figma HUD renk
referansı eklendi. İki Python flag modu, çözünürlük/LTR/RTL ve olay kontrolleri ile
MSVC Release artımlı derleme geçti. Canlı oyun testleri ve review bekliyor.
Ayrıntılar `docs/tasks/ui-02-hud-target-minimap.md` içindedir.

## UI-03 teslim durumu

Mevcut zindan kataloğu ve boss rehberi, sunucu verisiyle modern iki sekmeli ekrana
taşındı. Arama, filtre, sayfalama, bilet tooltip'i ve boş/bekleyen/hatalı cevap
durumları var. Liste ve geçiş CG/GC'ye taşındı; giriş koşulları sunucuda yeniden
doğrulanır. Boss kesim geçmişi ve ödül listesi mevcut backend tarafından sağlanmaz;
UI bunları varmış gibi göstermez. Yeni zindanlar FAZ 9 kapsamındadır.
Yerel game/db ve istemci MSVC Release ile C++/Python kontrolleri geçti; canlı oyun,
Linux/flag kapalı native derleme ve review bekliyor. Görev: `docs/tasks/ui-03-dungeon-journal.md`.

## UI-04 teslim durumu

Sistem seçenekleri Grafik/Ses/Oyun sekmelerine taşındı. Desteklenen gölge/sis/kamera,
ses ve yerel görünüm tercihleri Uygula/Geri al ve 15 saniyelik önizleme ile yönetilir.
Kamera kalıcıdır; config/BGM yazma hatasında önceki dosya korunur. CPU/GPU için
yeniden giriş açıklanır; çözünürlük salt okunur. Eski sosyal izinler ekranı UI-05'te
modernize edilir. MSVC istemci, Python ve native flag açık/kapalı kayıt testleri geçti;
canlı oyun/FPS, tam native flag kapalı istemci derlemesi ve review bekliyor.
Görev: `docs/tasks/ui-04-settings.md`; yerleşim referansı: `docs/design/previews/settings-ui04.png`.

## UI-05 teslim durumu

30 script layout'u ve procedural battle pass/loot/Yıldız Haritası/amblem ekranlarının
panel/text-button görselleri ortak tasarıma taşındı; chat yüzeyleri aynı paleti kullanır.
96 TGA, eski atlas crop boyutlarıyla eşleşir; slot, widget türü ve callback'ler korunur.
İki Python flag modu, üç çözünürlük/LTR/RTL ve gerçek diyalog/sistem olayları ile
MSVC artımlı hedef derlemesi geçti. Master gameplay fazları ve eski paket geçişleri
tamamlanmış sayılmaz. Canlı oyun, uzun/dinamik metinler, ölçek/FPS ve review açık.
Görev: `docs/tasks/ui-05-system-dialogs.md`; nihai görsel QA UI-06'dadır.

## UI-06 kaynak QA teslimi

Modern buton yazıları gerçek font ölçüsüne göre sığdırılır; tam metin ve özel
açıklamalar korunur. Loot/amblem/rün/aura/spirit ve battle pass ödül etiketleri
sınırlandırılır. Pasif düğmeler modern flag açıkken açıklama gösterir, click
engeli korunur. 161 TGA boyut/format/hash manifesti doğrulandı; temel seviyeler
toplamı yaklaşık 1,42 MiB, gerçek GPU residency/FPS ölçümü yapılmadı.
İki Python flag modu, native hover/click CTest 2/2 ve MSVC istemci geçti.
Popup/tek mesajlı onay metinleri satırlanır ve uzun içerik önceki/sonraki sayfalara
bölünür; native TextLine ile dört çözünürlükte kaynak testleri geçti.
Canlı oyun, DPI, diğer diyalog varyantları ve ekrandan uzun item tooltip davranışı, tüm ekranların
son QA'sı ve review açıktır. UI yenilemesinin bütünü tamamlandı sayılmaz.
Görev: `docs/tasks/ui-06-visual-qa.md`; manifest: `docs/design/ui06-asset-audit.json`.
