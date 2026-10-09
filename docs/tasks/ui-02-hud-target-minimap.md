# UI-02 — HUD, hedef canı, minimap, parti ve görev

Branch: `codex/ui-02-hud-target-minimap`. UI-01 PR #4 merge edildi; taban doğrudan main.
Modern görseller `ENABLE_MODERN_UI` arkasındadır. PR #5 Ready for review; Codex merge etmez.

## Kabul kriterleri

- [x] Alt HUD/HP/SP/ST için native ölçülü, sabit ve okunabilir dokular; boş bar zemini görünür.
- [x] Minimap çerçevesinin merkezi saydam; native harita renderer'ı ve buton ikonları korunur.
- [x] Hedef adı ve can çubuğu ayrı satırlarda; mevcut paketteki yüzde metinle gösterilir.
- [x] Uzun hedef/parti adı font ölçüsüyle kısalır; tam isim verisi korunur.
- [x] Parti can göstergesi sınırlandırılmış native bar; bağlantı durumu metin renkleri tutarlı.
- [x] Görev/atlas panelleri ve görev cevap butonları ortak yüzey renklerini kullanır.
- [x] Slot, kontrol, ikon, tuş/olay ve animasyon frame sayıları korunur.
- [x] İki Python flag modu, üç çözünürlük ve hedef LTR/RTL kontrolleri geçti.
- [x] Yerel MSVC Release artımlı derleme başarılı.
- [ ] Canlı oyunda hedef, HUD ve savaş uyarılarının birlikte görünümü doğrulandı.
- [ ] Canlı oyun elle testleri ve review tamamlandı.

## Elle test listesi

- [ ] Root/uiscript/locale ve altı yeni ETC dokusunu birlikte paketle.
- [ ] HP/SP/ST sıfır/dolu, iyileşme, EXP, skill cooldown ve quickslot sayfa/tuş olaylarını kontrol et.
- [ ] Uzun isimli normal canavar/boss hedefle; isim, yüzde, değişen can, hedef değiştirme/kapatma.
- [ ] Minimap aç/kapat, zoom, atlas ve native NPC/oyuncu/görev işaretleri.
- [ ] Parti üyesi uzun adı, bağlantı kesilmesi, canı ve rol/affect ikonları.
- [ ] Görev cevapları, ileri/geri, ESC ve arka plan resmi/cinema skin'i; panel içini gizleme.
- [ ] Savaşta affect/quest bildirimi, tooltip ve hedef panelinin çakışmasını kontrol et.
- [ ] 1024×768, 1280×720, 1920×1080, RTL locale; flag kapalı eski görünüm.
- [ ] Relog/kanal değişimi sonrası HUD ve hedef davranışı.

## Kanıt — 2026-10-07

- `tools/ui/check_hud_ui.py`: 15 gerçek HUD/locale sözlüğü, üç çözünürlük,
  iki flag modu; slot/kontrol/ikon/koordinat ve frame sayısı korunumu geçti.
- Gerçek UI loader, hedef sınıfı ve görev butonu native pencere stub'ıyla çalıştırıldı.
  Hedef 320/1024/1280/1920 genişlik ve LTR/RTL, negatif/aşırı yüzde, kapatma/reset;
  parti tam isim korunumu, çok yüksek sayılı gauge ve görev cevap olayı geçti.
- Altı TGA header/boyut/uzunluk kontrolü ve minimap merkezi alpha kontrolü geçti.
- `check_inventory_ui.py` ve `check_modern_ui.py`: UI-01/UI-00 regresyon kontrolleri geçti.
- Yerel CMake `--build m2dev-client-src/build --config Release --target UserInterface --parallel 4`,
  exit 0; `m2dev-client-src/build/ui-02-build.log`. C++ değişmedi; artımlı derlemedir.
- Figma node `7:8`: HUD doku renk/ölçü tablosu görsel kontrolü geçti; canlı oyun görüntüsü değildir.

Migration, CG/GC ve sunucu/quest içerik değişikliği yok. Sunucu derlemesi/açılışı,
MariaDB ve native C++ flag kapalı derleme bu aşamada çalıştırılmadı. Deploy yapılmadı.
Mevcut target paketi yalnız yüzde verir; mutlak boss canı veya yeni boss mekaniği
eklenmez. HP/SP/ST animasyonları aynı frame sayısında sabit modern dokuyu gösterir.
EXP, mevcut action/affect ikonları ve bildirim davranışı korunur; bu faz bütün oyunun
UI'ının bittiği anlamına gelmez. Güncel head için Claude review ve canlı kabul beklenir.

## 9 Ekim main geçişi

- #4 merge sonrası güncel main `e0c61f9a` üzerine yalnız UI-02 commit'i taşındı.
- Rebase range-diff kod değişikliği olmadığını doğruladı.
- HUD, envanter, modern temel ve sistem merkezi Python kontrolleri yeniden geçti.
- Canlı oyun, pack/deploy, relog ve kanal değişimi kontrolleri açık kalır.
