# UI-06 — Metin sınırları ve görsel paket doğrulaması

Branch: `codex/ui-06-visual-qa`; taban: güncel `main` (UI-05 PR #8 merge edildi).
Mevcut `ENABLE_MODERN_UI` kullanılır. Bu teslim kaynak ve native regresyon
kontrolleridir; nihai oyun içi görsel QA ve Claude review bekler.

## Kapsam

- Modern dokulu text-button yazısı, gerçek font ölçümüne göre alanına sığdırılır.
  Tam kaynak metin korunur ve satıra bölünen hover açıklamasında gösterilir.
  Kısa metne dönüşte otomatik açıklama kaldırılır; özel açıklama korunur.
- Loot kategori, amblem/rün/aura/spirit ve battle pass ödül etiketleri komşu
  kontrol alanına taşmaz. Tam açıklama ilgili kategori/işlem düğmesindedir.
  Item adı/adedi, seçim, ödül durumu ve callback verileri değiştirilmez.
- Native pasif düğme hover açıklaması flag açıkken gösterilir. Hover/pressed
  dokusu ve tıklama işlemi pasif kalır; flag kapalı eski davranış korunur.
- 161 modern TGA için format, ölçü, dosya uzunluğu, SHA256 ve atlas referans
  kontrolü. `docs/design/ui06-asset-audit.json` yeniden üretilebilir manifesttir.
- Popup ve tek mesajlı QuestionDialog'da uzun kelime/paragraf satırlanır; ekran
  yüksekliğini aşan metin önceki/sonraki sayfalara bölünür. Bütün metin korunur,
  sayfa geçişi onay/iptal tetiklemez. Kısa metne dönüşte navigasyon gizlenir.

## Kabul kriterleri

- [x] 12 buton genişliğinde uzun Türkçe metin taşması, tam açıklama ve kısa metne dönüş.
- [x] Özel tooltip'in caption güncellemesinde korunması, çok satır ve ekran kenarı.
- [x] Popup/tek mesajlı onay: native 20 px satır aralığı, sayfa/resize, kısa metne
      dönüş ve ayrı accept/cancel/Enter/ESC olayları dört çözünürlükte doğrulandı.
- [x] Üretim C++ hover/click metotlarında iki flag modu; pasif click engeli korunur.
- [x] UI-00/01/02/03/04/05 kaynak regresyonları ve TGA/atlas manifesti.
- [x] Flag açık MSVC Release istemci derlemesi.
- [ ] Tam native flag kapalı istemci derlemesi ve eski istemciyle oyun turu.
- [ ] Bütün ekranların canlı çözünürlük/DPI/etkileşim QA'sı.
- [ ] Ekrandan uzun item tooltip için erişilebilir kaydırma/pagination davranışı.
- [ ] Gerçek texture residency/FPS karşılaştırması ve Claude review.

## Doğrulama — 7 Ekim 2026

`python tools/ui/check_visual_qa.py` gerçek Button ve ToolTip metotlarını AST'den
yükler, native pencere adapterlerini taklit eder ve Tahoma 12 ile ölçer. Otomatik
caption açıklaması, açıkça atanmış açıklama, çok satır, parent proxy ve kenar
konumları iki Python flag modunda geçer. Bu test native render kanıtı değildir.
Manifest değişiklik sonrası `--write-report` ile yeniden üretilir; normal komut
dosyaların mevcut manifestle birebir eşleşmesini ister.

`python tools/ui/check_dialog_messages.py` gerçek PopupDialog/QuestionDialog ve
TextLine.SetText metotlarını çalıştırır. 800×600 dahil dört çözünürlükte uzun
Türkçe kelime, boş paragraf, bütün içeriğin korunması, sayfa sınırları, width
değişimi, kısa metne dönüş ve olay ayrımı iki flag modunda geçti. Native çizim
adapterleri stub'dır. İki mesajlı QuestionDialog2/TimeLimit ve input açıklama
varyantlarının kapsamlı satırlama/yerleşim kontrolü halen açıktır.

`tools/tests/ui06` üretim CButton hover/click gövdelerini izole C++ harness'e
çıkarır. MSVC Release CTest: **2/2 geçti**, flag açık ve kapalı; etkin düğme normal
hover/click yapar, pasif düğme yalnız flag açıkken tooltip çağırır ve tıklanmaz.

Önceki altı UI regresyon aracı tekrar geçti. UI-05 kontrolü 30 layout üzerinde
1024×768, 1280×720, 1920×1080 ve LTR/RTL verilerini karşılaştırır; bunlar canlı
ekran görüntüsü veya DPI testi değildir. MSVC Release UserInterface hedefi geçti;
yerel log: `m2dev-client-src/build/ui-06-build.log`.

161 TGA toplam **1.494.630 byte** disk alanıdır. Tüm temel BGRA32 seviyelerinin
toplamı **1.491.732 byte**, yaklaşık **1,42 MiB**. Mipmap, driver overhead,
yüklenmiş texture seti ve eski UI ile fark ölçülmemiştir; FPS sonucu yoktur.
Sunucu/quest/migration/açılış testleri bu UI tesliminde çalıştırılmadı.

## Elle test listesi

- [ ] Üç çözünürlükte ve Windows %100/%125/%150 DPI'da bütün ekranları aç.
- [ ] Kısa/uzun Türkçe ve AE/RTL locale yazıları, seçili/pasif/hover durumları.
- [ ] Buton caption değişimi, ödül claim durumu, kilitli ödül açıklaması, mühür
      sekme değişimi, loot kaydet/yeniden aç; ekran kenarında açıklama.
- [ ] Uzun onay/popup mesajı, çok satırlı bilgi, input odağı, Enter/ESC.
- [ ] Envanter drag/drop, yüksek efsun/soket sayılı ve ekrandan uzun item tooltip.
- [ ] Chat resize, HUD/party/boss, zindan filtre/giriş, grafik preview/relog.
- [ ] Aynı sahne, çözünürlük ve grafik ayarlarında eski/modern UI FPS ve texture
      residency ölçümü; soğuk/sıcak açılış, 60 saniye medyan ve düşük FPS değerleri.
- [ ] Sunucu açılışı/syserr, tam native flag kapalı derleme ve Claude review.

## Deployment ve açık işler

Yeni C++ hover davranışı nedeniyle eşleşen istemci binary ile root paketlerini
birlikte dağıt. Önceki UI-00–05 ETC/UI script/locale paketleri gereklidir. Bu PR
yeni doku veya SQL migration eklemez. Geri dönüşte eşleşen eski binary ve paketler
kullanılır. Üretim pack arşivi ve canlı dağıtım bu teslimde oluşturulmadı.

Popup/tek mesajlı onayın kaynak kontrolleri geçti; canlı oyun ve diğer diyalog
varyantları, ekrandan uzun item tooltip, DPI ve bütün locale kombinasyonları
henüz bitmiş sayılmaz. Motorun mevcut mouse-wheel akışı kameraya gider;
tooltip kaydırması ayrı event yönlendirme ve gerçek oyun doğrulaması gerektirir.
Yeni boss modelleri, item ikon
setleri ve oynanabilir zindanlar bu QA tesliminin parçası değildir. Master planın
FAZ 1 teknik borçları ve sonraki gameplay fazları ayrı PR'larda devam eder.

## Main üzerine taşıma — 12 Ekim 2026

#8 merge edildikten sonra yalnız UI-06 commitleri main üzerine taşındı.
UI-05 test çakışması canonical `uimodern` / `uimodernsystemdata` importları
korunarak çözüldü; yeni UI-06 importları ve testleri de aynı isimleri kullanır.
Claude review'daki literal `/n` metninin satır sonuna dönüşmesi düzeltildi;
URL/dosya yolu ve legacy `\n` için gerçek TextLine/helper regresyonu eklendi.
Main'deki AppendTextLine sözleşmesine uyum için buton açıklaması
AppendDescription ile satırlanır; uzun caption ekran sınırı testi geçer.
Özel tooltip yerine metin tooltip atanırken eski pencere gizlenir ve kontrol edilir.

Canlı görsel/DPI/FPS kabulü ve tam native flag kapalı istemci hâlâ açık.
Tooltip x/y offset uyumu, ölçüm pencerelerinin optimizasyonu ve dialog callback
ömür yönetimi Claude'un düşük öncelikli kalan review notlarıdır; bu taşıma
bunların tamamlandığını iddia etmez. Güncel test sonuçları PR açıklamasındadır.
