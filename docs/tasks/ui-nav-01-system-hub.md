# NAV-01 — Aranabilir Sistem Merkezi

Kaynak: kullanıcının video analizinden sonraki devam talebi ve
[tasarım PR #16](https://github.com/CeyhunOzcorapsiz/M2DEV/pull/16).
Bağımlılık: main'e alınmış UI-00 (PR #3). NAV-01 mevcut UI-01–06 zincirine
bağlı değildir; kendi güncel main tabanlı `codex/ui-nav-01-system-hub` PR'ıdır.
Bu iş yeni gameplay sistemi veya FAZ 5 mühür uygulaması değildir.

## Kapsam ve giriş

- Envanterdeki mevcut yan toolbar'a, `ENABLE_MODERN_UI` açıkken **MENU** düğmesi.
  Envanter → MENU ile Sistem Merkezi; seçili sistem → Ekranı Aç ile mevcut ekran.
- Dört grup: Karakter/Build, Keşif/Görev, Zanaat/Pazar, Koleksiyon/Pet.
  Tümü/Favoriler, altışar satırlık sayfalama, TR/EN ad ve alias araması.
- 16 katalog girdisi: 11 mevcut ekran ve beş planlı özellik. Planlı girdiler
  sebep/bağımlılık açıklaması gösterir; aç düğmesi pasiftir. Eski amblem taslak
  ekranı yeni Build Atölyesi tamamlanmış gibi sunulmaz.
- Açma yolları yalnız mevcut Interface metotlarıdır; filtre, arama/Enter,
  favori ve menu açılışı ağ paketi veya gameplay işlemi başlatmaz.
  Oyuncu açıkça bir ekran açarsa o ekranın mevcut protokolü aynen çalışır.
- Yeni kısayol yok; I/V/N/F5–F12 ve mevcut toolbar düğmeleri korunur.

## Flag ve yaşam döngüsü

- `ENABLE_MODERN_UI` kapalı/eksik: menü girişi yok, eski on düğme/268 px toolbar
  aynı; Interface metodu hub import etmeden döner. C++ flag/protokol değişmedi.
- Hub yalnız ilk kullanımda yüklenir; Interface Close/HideAllWindows menüyü kapatır,
  IME odağını bırakır. Destroy event'leri/owner referansını temizler.
- Mevcut 48 modern TGA kullanılır; yeni raster veya marka asset'i üretilmedi.
  Pencere 720×520; açıklama sarma native TextLine.GetTextSize ile ölçülür.
  Engine UI ölçeği, gamepad ve yeni render ayarları bu dilimin dışındadır.

## Favori sözleşmesi

İstemci çalışma dizininde `m2dev_system_hub_favourites.json`; aynı istemciyi
kullanan karakterler için ortak kişisel gezinme tercihi. Sunucu gücü, item
sahipliği veya hesap otoritesi değildir. Bilinen string ID listesi, en fazla
4096 byte okuma; bozuk/yanlış tip/çok büyük dosyada boş oturum ve açıklama.
Tek kullanıcı tercihi dosyası exclusive temp + atomic replace ile yazılır;
yazılamazsa değişiklikler bu oturumda kalır ve görünür hata vardır. Eşzamanlı
iki istemci son yazanın tercihini kullanabilir; ekonomi/oyun verisi etkilenmez.
Dosya ve yalnız hub temp dosyaları Git'e eklenmez.

## Kabul ve kanıt

- [x] Dört amaç grubu, tek katalog, mevcut/planlı ayrımı ve explicit açma.
- [x] TR/EN, UTF-8/CP1254 arama; Türkçe İ/ı ve aksan normalizasyonu.
- [x] Favori filtreleri/kalıcılık, bozuk ve read-only dosya hataları.
- [x] IME arama, Enter'ın filtre dışında aksiyon üretmemesi, sayfalama,
  stale seçimin temizlenmesi, ESC/focus ve pencere açma hatasında geri dönüş.
- [x] Gerçek toolbar ve Interface flag guard'ı test edildi; kapalı mod eski görünüm.
- [x] Üretim modülleriyle UI stub, gerçek TGA yükleme ve buton parent sınırları.
- [x] Python syntax ve önceki modern pazar/Unicode regresyonları.
- [ ] Güncel PR Linux game/db + MariaDB CI; kanıt PR açıklamasına yazılır.
- [ ] Gerçek istemcide font, click/focus, root pack ve relog kabulü.

`tools/ui/check_system_hub.py`: dört model testi + üretim UI entegrasyonu;
normal Python ve optimize modda çalışır. Stub testi native render/oyun testi
değildir. Client C++/paket/DB değişmediğinden bu dilim için MSVC/quest ve
gerçek sunucu açılışı tekrarlanmadı.

## Elle test

- [ ] Root pack'e iki yeni modül ve değişen interface/inventory birlikte alınır;
  ETC modern dokuları ve ENABLE_MODERN_UI açık mevcut istemciyle MENU açılır.
- [ ] I → MENU; grup, TR/EN alias, İ/ı, sonuçsuz arama, Temizle ve tüm sayfalar.
- [ ] Planlı pet/build/kozmetik/craft/journey girdilerinde açma pasif;
  mevcut hedefte yanlış pencere veya otomatik gameplay işlemi yok.
- [ ] Arama/Enter yalnız filtreler; tek açık tıklaması doğru ekranı açar.
- [ ] Favori ekle/çıkar, filtrede son favoriyi kaldır, yeniden aç/relog;
  dosya bozuk/yazılamaz durumda oturum ve hata metni.
- [ ] ESC/title close, sürükleme, chat odağı, karakter çıkışı ve yeniden giriş;
  kapalı panelden callback veya oyun input engeli kalmaz.
- [ ] TR/EN fontları ve 1024×768, 1280×720, 1920×1080; envanter yanındaki
  11 düğme görünür, başlık/uzun açıklama/maliyet metni taşmaz.
- [ ] Flag kapalı/eksik app sabitinde eski on toolbar düğmesi ve kısayollar.

Teslim düşük riskli UI gezinme PR'ıdır. Item/yang/pazar mutation/protokol
değişikliği içermez; Codex merge etmez. Oyun UI modernizasyonu bu dilimle bitmez.
