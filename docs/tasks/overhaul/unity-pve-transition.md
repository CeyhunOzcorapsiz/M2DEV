# Unity ve PvE dönüşümü — yürütme kaydı

Kaynak: [15 Ekim dönüşüm planı](../../design/UNITY_PVE_TRANSITION_2026-10-15.md).
Kullanıcı onayı: Unity yönü, eski içerik sadeleştirme, seçilebilir UI, gerçek ayarlar ve GM test alanı.

## Sıra

1. U00: plan PR'ı, mimari review ve görev envanteri. Yalnız belge/veri; runtime değişmez.
2. U01: açık #76'nın review/merge sonucunu doğrula; bağımlı çalışma güncel main'den başlar.
3. U02: GM test alanı; ilk öncelik kullanıcıya mevcut mekanikleri deneyebilme olanağı vermek.
4. U03: eski görev/NPC üretici ve tüketicilerini çıkar; temizliği küçük kritik PR'lara böl.
5. U04: Unity gerçek sunucu dilimi; örnek sahneyi tam istemci diye teslim etme.
6. U05–U10: UI düzenleri, grafik ayarları, başlangıç akışı, sistem eşitliği, PvE içerik ve global hazırlık.

Her paketin kabul ve elle test listesi kaynak planın 8–10. bölümlerindedir.
Her PR doğrudan main'e, Ready for review; bağımlı paket önceki merge'i bekler.
Bu plan mevcut #76'ya eklenmez ve onun tamamlandığını varsaymaz.

## U00 kabul

- [x] Eski istemci / Unity / mevcut sunucu sınırları tanımlandı.
- [x] Kaynakların resmi/topluluk ayrımı ve doğrulanamayan iddialar belirtildi.
- [x] 229 manifest satırı ilk tarama CSV'sine aktarıldı; hepsinin kaynak dosyası bulundu.
- [x] Temizlik adayları karar değil, bağımlılık incelemesi olarak işaretlendi.
- [x] Üç UI düzeni ve ayarların gerçek motor tüketimi için kabul tanımlandı.
- [x] Test alanında ekonomi, yetki, relog ve dönüş davranışı tanımlandı.
- [ ] Claude mimari incelemesi ve kullanıcı merge'i.

## U02 ilk erişim teşhisi (15 Ekim)

- GM adı kullanıcı tarafından hatırlanmıyor; parola istenmedi.
- 127.0.0.1:3306 bağlantısı reddedildi.
- Mevcut geliştirme aracındaki MariaDB 13.0 veri diziniyle başlatma denendi.
- Sunucu `InnoDB: The data file './ibdata1' must be writable` hatasıyla durdu.
- GM tablosu okunamadı; karakter/koordinat/item verisi değiştirilmedi.
- Sistem veri dizini izinleri gevşetilmedi. Yerel DB'nin uygun yetkiyle açılması veya
  doğrulanmış yerel test kopyası gerekir. Sonrasında GM kimliği ve harita doğrulanacak.
- Unity Editor standart dizinlerde bulunamadı; kurulum/lisans oturumu ön koşulu açık.

## Henüz yapılmayanlar

- Unity projesi derlenmedi veya telefonda çalıştırılmadı.
- Eski görev/NPC/eşya silinmedi; runtime bağımlılık grafiği tamamlanmadı.
- Test haritası kurulmadı, karakter ışınlanmadı.
- Yeni UI düzenleri ve yeni grafik ayarları uygulanmadı.

Bu durumlar kullanıcıya tamamlandı diye bildirilmez.
