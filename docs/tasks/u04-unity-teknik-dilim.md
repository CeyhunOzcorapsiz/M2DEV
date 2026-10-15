# U04 — Unity teknik dilimi

Durum: **planlandı**
Branch: henüz açılmadı
Bağımlılık: U03 merge

## Kapsam

Unity 6 LTS projesi oluşturma ve mevcut C++ sunucuya bağlanan minimum oynanabilir
akış:

1. **Auth/Login** — mevcut login paketleriyle sunucuya bağlanma
2. **Karakter seçimi** — mevcut karakter listesi okuma
3. **Hareket** — karakter hareketi, sunucu düzeltmesi
4. **Mob/NPC görünümü** — varlık spawn/despawn
5. **Savaş** — saldırı, hasar, ölüm, diriliş
6. **Mühür** — mühür takma/çıkarma, etki görüntüleme
7. **Loot** — ganimet toplama, envanter güncelleme
8. **Relog** — güvenli çıkış ve yeniden giriş

### Protokol
- C++ packet header'lar → C# karşılıkları (`static_assert` boyut eşleşmesi)
- Sürümlü protokol şeması
- WSS adaptörü (web hedefi için): oturum bağlama, paket sınırı, rate limit

### Asset dönüşümü
- Model/iskelet/animasyon pipeline prototipi
- Harita çarpışma verisi import
- Doku/materyal URP uyumlulaştırma

### Hedef platformlar
- PC (birincil)
- Android (gerçek cihazda test)
- Web (WSS bağlantı denemesi)

## Kabul

- [ ] PC'de giriş → hareket → mob → savaş → mühür → loot → relog çalışıyor
- [ ] Gerçek Android cihazda aynı akış çalışıyor
- [ ] Web tarayıcıda en az bağlantı kurulabiliyor
- [ ] Paket hatası/kopma senaryoları test edilmiş
- [ ] Frame-time ölçümleri kayıtlı
- [ ] Eski istemciyle özellik eşitliği tablosu güncel
