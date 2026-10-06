# UI-01 — Envanter, ekipman ve tooltip

Branch: `codex/ui-01-inventory-tooltip`. Bağımlılık: UI-00 PR #3.
Kapsam: envanter/ekipman/kostüm panelleri, kemer slot dokusu ve ortak tooltip.
`ENABLE_MODERN_UI` kapalıyken eski panel sınıfları ve dokular kullanılır.

## Kabul kriterleri

- [x] Native ölçülerde 11 TGA: slot, ekipman zemini, sekme ve kapatma durumları.
- [x] Beş gerçek UI sözlüğünde slot ID, geometri, çocuk adı ve diğer veriler korunuyor.
- [x] UI yükleyicisi modern panel/başlık tiplerini destekliyor; iki flag modu kontrol edildi.
- [x] Kapatma olayları ve sağdan sola başlık konumu otomatik kontrolden geçti.
- [x] Uzun tooltip sözcükleri native font ölçüsüyle bölünüyor; ekran konumu negatif olmuyor.
- [x] Figma doku geometrisi tablosu mevcut tokenlara bağlı; görsel kontrol yapıldı.
- [x] Yerel MSVC Release artımlı derleme başarılı.
- [ ] Canlı oyunda adet, kilit, efsun, soket ve antiflag renkleri görünür.
- [ ] Canlı oyunda sürükle-bırak, çok hücreli eşya ve ticaret akışları doğrulandı.

## Elle test listesi

- [ ] ETC'ye 11 yeni TGA, root'a Python değişiklikleri ve uiscript/locale paketlerine güncel sözlükleri ekle.
- [ ] Envanteri aç/kapat/sürükle; iki çanta ve ekipman sekmesini değiştir.
- [ ] 1×1, 1×2, 1×3 eşya; dolu çanta, yığın adedi, kilit, efsun, soket ve giyilememe rengi.
- [ ] Eşyayı taşı, kuşan/çıkar, kostüm/kemer aç; depo ve ticaretle aktarım yap.
- [ ] Tooltip'i dört ekran kenarında, Türkçe uzun isim/açıklama ve geri sayımlı eşyada kontrol et.
- [ ] 1024×768, 1280×720, 1920×1080 ve RTL locale ile kontrol et.
- [ ] Flag kapalı istemcide eski dokular, kapatma ve eşya olaylarını kontrol et.
- [ ] Relog/kanal değişimi sonrası pencere ve tooltip'i tekrar aç.

## Doğrulama — 2026-10-07

- `tools/ui/check_inventory_ui.py`: gerçek beş sözlük ve gerçek loader/tooltip kodu,
  native pencere stub'ı ve Windows Tahoma 12 ölçümüyle geçti. İki flag modu,
  LTR/RTL kapatma konumu, uzun sözcük ve ekran kenarı kontrolleri mevcut.
- `tools/ui/check_modern_ui.py`: UI-00 pazar pilotunun iki flag modu tekrar geçti.
- MSVC: `cmake --build m2dev-client-src/build --config Release --target UserInterface --parallel 4`,
  exit 0; yerel log `m2dev-client-src/build/ui-01-build.log`. C++ değişmedi;
  bu artımlı derlemedir. Python/texture davranışı canlı oyun testi gerektirir.
- Figma node `6:2`: ekipman geometrisi, slot ve sekme renkleri görsel olarak kontrol edildi.
- Sunucu/quest/migration ve gerçek oyun açılışı bu aşamada çalıştırılmadı.

Eşya ikonları, slot olayları, CG/GC ve DB değişmedi; migration yok. Sunucuya veya
istemci paketlerine deploy yapılmadı. Para yuvası ve mevcut araç çubuğu ikonları
korundu; kemer penceresinde yalnız slot dokusu değişti. Ekrandan yüksek tooltip
negatif konuma gitmez, ancak kaydırma eklenmediği için bütün içeriğin görünmesi
garanti edilmez; aşırı uzun içerik UI-06 kontrolünde ayrıca ele alınır.
Claude review kullanıcı talebiyle beklemede; bu faz review edilmiş sayılmaz.
