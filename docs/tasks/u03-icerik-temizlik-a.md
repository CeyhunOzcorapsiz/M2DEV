# U03 — İçerik temizliği A

Durum: **planlandı**
Branch: henüz açılmadı
Bağımlılık: U02 merge

## Kapsam

- Aktif quest/NPC/drop/shop bağımlılık grafiği çıkarılması
- PvP girişlerinin oyuncu yüzeyinden kaldırılması:
  - `arena_manager`, `guild_war_bet`, `guild_war_join`, `guild_war_observer`
- Eski mevsimsel etkinliklerin emekliye ayrılması:
  - christmas_*, easter_*, halloween_*, ramadan_*, valentine_*, olympic_*, harvest_*
  - ride_halloween, ride_ramadan, ride_xmas, ride_mystery_boxes
  - knut_shop_box, assassin_shop_box, christmas_costume_shop_box
  - mystery_key, event_mystery_box
- Dragon Soul girişlerinin Mühür Kasası (K20) lehine kaldırılması:
  - dragon_soul, dragon_soul_refine, dragon_soul_shop
  - dragon_soul_daily_gift, dragon_soul_daily_gift_mgr
- Test görevlerinin locale_list'ten çıkarılması:
  - test_att_resist, notify_test_server
- Stale compiled object handler temizliği

## Kabul

- [ ] locale_list'ten kaldırılan her kayıt için bağımlılık analizi yazılmış
- [ ] Yeni ve eski karakterle görev menüsü test edilmiş
- [ ] NPC spawn/drop etkilenmemiş
- [ ] Kaldırılan quest'lerin object dosyaları dağıtımdan çıkarılmış
- [ ] Item vnum yeniden kullanılmamış
- [ ] Sahip olunan eşyalar korunmuş


## PR #81: görev manifesti dilimi

33 PvP, Dragon Soul, test ve eski mevsim görevi locale_list'ten çıkarıldı. Bu PR yalnız görev manifestini değiştirir; eşya silme/dönüştürme veya tüm drop/shop üreticilerini emekliye ayırma uygulaması değildir. make.py temiz derlemesiyle eski derlenmiş handler'lar dağıtımdan kaldırılmalıdır.

Claude'un sahipli eşya koşulu açık kalır: canlı öncesi doğrulanmış DB sıfırlama veya review yorumundaki vnum sorgusunun sıfır olması/dönüşüm planı gerekir. Gerçek oyuncu DB'sinde bu kontrol yapılmadı. Eski etkinlik üreticileri ve kapatılmış handler eşyalarının drop/shop kaynakları ayrıca temizlenmelidir; açık üretici denetimi tamamlanmış sayılmaz. Oyun içinde doğrulanmadı.


## Üretici takibi

Shop/drop/event ve stale quest üreticileri için uygulama ve ayrı kabul kaydı: [u03-retired-item-sources.md](u03-retired-item-sources.md). Sahipli eşya dönüşümü veya sıfır kurulum kabulü bu kaynak kapatma işiyle tamamlanmış sayılmaz.
