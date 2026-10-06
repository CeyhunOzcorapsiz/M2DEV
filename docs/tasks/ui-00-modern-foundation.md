# UI-00 — Ortak modern UI altyapısı ve pazar pilotu

Kapsam: [UI modernizasyon planı](../UI_MODERNIZATION_PLAN.md), ilk satır.
Branch: `codex/ui-modern-foundation`; bağımlılık: FAZ 1 pazar istemci değişiklikleri.
Bu PR diğer oyun fazlarıyla birleştirilmez; Codex merge etmez.

## Kabul kriterleri

- [x] Ortak primary/secondary/danger butonları; normal/hover/basılı/pasif dokular.
- [x] Token dosyası ve bağımlılıksız TGA üretim aracı.
- [x] Native buton olayı ve locale fontu korunuyor.
- [x] `app.ENABLE_MODERN_UI=0` veya eski istemcide legacy texture seçimi (Python kontrolü).
- [x] Pazar sekmeleri ve 15 butonun üst container sınırları içinde kalması.
- [x] Enter ile tipli arama ve sekme olaylarının otomatik kontrolü.
- [x] Figma değişkenleri ve 12 doku varyantının görsel kontrolü.
- [x] MSVC istemci Release derlemesi (flag açık).
- [ ] Canlı oyun elle testleri.

## Elle test listesi

- [ ] TGA'ları ETC paketine, Python dosyalarını root paketine ekle; güncel istemciyi aç.
- [ ] F11 ile pazar yönetimi/piyasa sekmeleri, uzun başlıklar ve Türkçe metin.
- [ ] Mouse hover/basılı, pasif/aktif buton metni ve seçili sekme.
- [ ] Enter/arama/yenile; sonuçsuz arama ve hata cevabı.
- [ ] Pencere sürükleme, kapatma/tekrar açma ve kanal değişimi.
- [ ] 1024×768, 1280×720 ve 1920×1080 çözünürlüklerde görünüm.
- [ ] Flag kapalı veya eski istemci ile eski texture ve olayların çalışması.

Migration ve yeni paket yok. Üretim sunucusuna veya istemci paketlerine otomatik
deploy yapılmaz. Pazar para/eşya transaction düzenlemesi bu UI PR'ının kapsamı
dışındadır; FAZ 1 görevinde sürer.

## Doğrulama kanıtı — 2026-10-06

- MSVC: CMake `--build m2dev-client-src/build --config Release --target UserInterface
  --parallel 4`, exit 0. Çıktı `build/bin/Release/Metin2_Release.exe`; yerel log
  `build/modern-ui-build.log`. Vendor Python zlib PDB LNK4099 uyarıları mevcut.
- `tools/ui/check_modern_ui.py`: gerçek Python UI modülleriyle iki flag modu,
  TGA yükleme, 15 buton sınırı, Enter/arama/sekme olayları ve pasif metin geçti.
  Native pencere stub'ıdır; canlı oyunda render/tıklama kanıtı değildir.
- `tools/tests/phase1/check_offline_shop_ui.py`: Unicode/tipli arama ve hata
  senaryoları geçti.
- Windows Tahoma 12 font ölçümü: dokuz etiket yatay padding ile sığıyor.
- Figma `4:16` doku durum tablosu görsel olarak incelendi; 12 varyant sığıyor.
- Native C++ flag kapalı derleme ve canlı oyun elle testleri henüz yapılmadı.
