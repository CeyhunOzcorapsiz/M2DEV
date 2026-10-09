# UI-01 — Envanter, ekipman ve tooltip

Branch: `codex/ui-01-inventory-tooltip`. Taban: güncel main; UI-00 PR #3 birleşti.
Kapsam: envanter/ekipman/kostüm panelleri, kemer slot dokusu ve ortak tooltip.
`ENABLE_MODERN_UI` kapalıyken eski panel sınıfları ve dokular kullanılır.

## Kabul kriterleri

- [x] Native ölçülerde 11 TGA: slot, ekipman zemini, sekme ve kapatma durumları.
- [x] Beş gerçek UI sözlüğünde slot ID, geometri, çocuk adı ve diğer veriler korunuyor.
- [x] UI yükleyicisi modern panel/başlık tiplerini destekliyor; iki flag modu kontrol edildi.
- [x] Kapatma olayları ve sağdan sola başlık konumu otomatik kontrolden geçti.
- [x] Uzun açıklama sözcükleri native font ölçüsüyle bölünüyor; ekran konumu negatif olmuyor.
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

## Main'e geçiş ve review düzeltmeleri — 2026-10-08

- UI-00 #3 merge doğrulandı; yalnız UI-01 commit'i `origin/main` üzerine taşındı.
  #5–#10 branch'leri değiştirilmedi. Eski uç yerel
  `refs/codex-backups/ui01-main-20261008` referansında korundu.
- `AppendTextLine` tek satır ve tek nesne döndürme sözleşmesini koruyor;
  renk/link etiketleri, boşluklar ve geri sayım güncellemeleri bölünmüyor.
  Otomatik satır bölme yalnız açıklama API'sinde uygulanıyor. Aşırı uzun
  başlık veya etiketli satırlar ekrana sığmayabilir; bu canlı kabul maddesi açık.
- Modern açıklama ölçüm nesnesi tooltip başına yeniden kullanılıyor;
  font değişince tekrar ayarlanıyor. Sözcük önce bütün ölçülüyor, gerekirse
  en uzun sığan parça ikili aramayla bulunuyor. Tek karakterli geniş glif
  sınırı aşabilir; döngü yine ilerler.
- `check_inventory_ui.py` ve `check_modern_ui.py`: yeni tabanda iki flag modu geçti.
  Beş sözlüğün geometri/ID kontrolü; gerçek loader; LTR/RTL başlık; açıklama
  bölme; renk/link/boşluk koruma; satır nesnesini güncelleme; ölçüm nesnesini
  tekrar kullanma; ekran kenarı ve pazar kontrolleri geçti. Native stub testi
  gerçek istemci render/drag-drop/kanal değişimi testi sayılmaz.
- Migration, paket ve C++ değişikliği yok. Yeni head'in CI ve MSVC sonuçları
  PR açıklamasında ayrıca kaydedilir. Pack/deploy ve canlı elle test yapılmadı.
- Faz UI-01 kod teslimi hazır; Claude faz sonu review'ı bekliyor. Canlı kabul
  ve faz sonu review tamamlanmadan oyun davranışı tamamlandı sayılmaz.
