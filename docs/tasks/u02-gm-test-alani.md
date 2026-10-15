# U02 — GM test alanı

Durum: **planlandı**
Branch: henüz açılmadı
Bağımlılık: U01 merge

## Kapsam

UNITY_PVE_PLAN.md §8'deki tüm test alanı istasyonları:
- Tek hedef kukla, mob grubu, metin taşı, boss, kısa zindan, efekt köşesi
- `ENABLE_DEV_TEST_LAB` feature flag (kapalı varsayılan)
- Tipli CG/GC paneli (chat command yok)
- Mühür seti, damga/yazıt, yemin, yoldaş rolü kitleri
- +0/+5 kıyas, hasar/cooldown/bağışıklık görüntüleme
- Sıfırlama, ekonomi yalıtımı, ışınlama ve güvenli çıkış

## Kabul

- [ ] İki farklı ekolle bütün istasyonlar test edilmiş
- [ ] Boss ve metin taşı test edilmiş
- [ ] Kısa zindan girip çıkılmış
- [ ] Relog/ölüm/kopma sonrası güvenli dönüş
- [ ] GM olmayan hesapla erişim reddedilmiş
- [ ] Pazar/posta/takas kapıları test alanında kapalı
