# UI-05 — Sistem ekranları ve ortak diyaloglar

Branch: `codex/ui-05-system-dialogs`; UI-04 PR #7 merge edildi; PR #8 doğrudan main tabanlı ve Ready for review.
Flag: mevcut `ENABLE_MODERN_UI`. Bu PR sunum katmanını değiştirir; oyun sistemleri
ve onların master-plan fazları tamamlandı sayılmaz. Claude review beklemede.

## Kapsam

- 30 gerçek layout: karakter/beceri/Paragon/build, NPC mağaza, depo, takas,
  geliştirme/üretim, messenger, özel pazar, eski oyun seçenekleri, menü/müzik ve
  onay/giriş/popup/restart diyalogları. Locale AE karşılıkları dahil.
  Kesin liste `docs/design/ui05-layouts.json` içindedir.
- Procedural battle pass, loot filtresi, Yıldız Haritası ve amblem/rün ekranlarında
  ortak panel/buton görselleri; chat yüzeylerinin ortak palete geçirilmesi.
- Eski public atlasın sekiz text-button boyutu için 96 TGA. Boyutlar atlasın gerçek
  crop koordinatlarından alınır. Icon-only düğmeler, skill/item ikonları korunur.
- Eski UI-00/01/02/03/04 özel ekranları mevcut modern bileşenlerini kullanmaya devam eder.

## Kabul kriterleri

- [x] Board/titlebar ve text-button görünümü ortak palete taşınır.
- [x] Native button/radio/toggle widget türleri ve callback sözleşmeleri korunur.
- [x] Layout adı, slot ID, koordinat/boyut, item/skill verileri ve giriş alanları değişmez.
- [x] Eski atlas ile yeni button texture boyutları birebir eşleşir.
- [x] Script butonlarında pasif doku; procedural text-buttonlarda pasif doku desteği.
- [x] Flag kapalı layout ve procedural görselleri eski haliyle çalışır.
- [x] Gerçek diyalog accept/cancel/Enter/ESC ve mevcut sistem callback regresyonları.
- [x] Üç çözünürlük/LTR/RTL layout karşılaştırması ve artımlı istemci derlemesi.
- [ ] Canlı oyunda tüm ekranların drag/drop, odak, resize ve tooltip kontrolü.
- [ ] Uzun locale/metin, dinamik içerik ve nihai ölçek/texture/FPS QA (UI-06).
- [ ] Tam native flag kapalı istemci derlemesi ve Claude review.

## Elle test listesi

- [ ] Karakter/skill/Paragon sayfaları, skill tooltip/drag, build seçimi ve kapanış.
- [ ] NPC satın alma/satış, takas onayı, depo taşıma; item/slot/adet korunması.
- [ ] Refine/cube/Dragon Soul: maliyet, malzeme, seçim, accept/cancel/sonuç.
- [ ] Battle pass görev/ödül sayfaları; gerçek backend cevaplarına göre pasif düğmeler.
- [ ] Loot kategori/min refine/master düğmeleri; kaydet, yeniden aç ve engine filtresi.
- [ ] Yıldız Haritası sekme/node/build ve amblem/rün sekmeleri; mevcut mekanik davranışı.
- [ ] Messenger, chat/log resize, input odak, Enter/ESC, onay/popup/miktar diyalogları.
- [ ] 1024×768, 1280×720, 1920×1080, RTL, uzun isim/tooltip ve yüksek DPI.
- [ ] Flag kapalı eski ekranlar; sunucu açılışı/syserr ve tam oyun turu.

## Doğrulama — 7 Ekim 2026

- `tools/ui/check_system_ui.py`: 30 layout, üç çözünürlük ve LTR/RTL; bütün
  alan/slot verileri ve atlas button boyutları korundu. Gerçek Button loader,
  Input/Question/Popup accept/cancel/Enter/ESC; battle pass, loot, amblem ve
  Yıldız Haritası sekme callback'leri iki flag modunda geçti. Native stub kullanılır;
  bu test gerçek oyun render/drag-drop kanıtı değildir.
- `generate_system_buttons.py`: 96 mevcut atlas ölçülü native TGA ve boyut manifesti.
  Doku referansı `docs/design/previews/system-buttons-ui05.png`; screenshot değildir.
- MSVC Release UserInterface artımlı derleme: geçti; `build/ui-05-build.log`.
  Bu PR native C++ değiştirmez; Python/doku davranışı regresyon araçlarıyla kontrol edilir.
- UI-00/01/02/03/04 Python regresyonları tekrar geçti.
- Canlı oyun, native flag kapalı tam derleme, FPS ve review yapılmadı.
- Server/quest/migration değişmez; bu PR'da ilgili derleme/DB/açılış testleri çalıştırılmadı.

## Sınırlar ve deployment

Yeni gameplay/protokol eklenmez. Battle pass'in mevcut chat akışı FAZ 1-C'deki
tipli paket ve idempotent ödül işidir; Paragon/mühür/rün backend'leri ilgili master
fazlarında tamamlanır. Mevcut statik/demo içerik bu görsel değişiklikle sunucu
verisi veya bitmiş sistem haline gelmez. PvP geliştirilmez.

Root/UI script/locale/ETC paketlerini birlikte güncelle; yeni
`uimodernsystemdata.py`, `uimodern.py` ve 96 TGA birlikte bulunmalı.
SQL migration yok. Geri dönüşte eşleşen önceki UI paketleri kullanılır.
Metin ve dinamik içeriklerin tamamına ait taşma/ölçek kontrolü UI-06 kapsamında açık kalır.

## 12 Ekim main geçişi ve review takibi

- Güncel main 9ec13f5d üzerine yalnız UI-05 taşındı.
- uiModern/uiModernSystemData import'ları gerçek dosya adıyla aynı uimodern/uimodernsystemdata biçimine getirildi.
- Testte büyük harfli modül takma adları kaldırıldı; asset Python kaynaklarında eski yazımı reddeden kontrol eklendi. Böylece Windows dosya sistemi import hatasını maskeleyemez.
- NativeStub kontrolleri gerçek istemci render/etkileşim kanıtı değildir. Canlı pencere açma ve karışık hover/pressed görsellerin kabulü açık kalır.
- Faz UI-05 kod teslimi hazır, Claude faz sonu review'ı bekliyor. Codex merge etmez.
