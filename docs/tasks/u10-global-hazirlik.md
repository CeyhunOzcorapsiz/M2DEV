# U10 — Global hazırlık

Durum: **planlandı**
Branch: henüz açılmadı
Bağımlılık: U09 merge

## Kapsam

- TR/EN çok dil altyapısı (çeviri anahtarları, font desteği)
- CDN/patch dağıtım sistemi
- Gözlemleme (observability): sunucu metrikleri, hata takibi, ekonomi alarmları
- Backup/restore prosedürleri
- Yük testi (artan eşzamanlı kullanıcı)

## Kabul

- [ ] TR ve EN'de tam oynanabilir
- [ ] CDN/patch sistemi çalışıyor
- [ ] Artan eşzamanlı kullanıcı yükü test edilmiş
- [ ] Kötü ağ koşullarında test yapılmış
- [ ] Backup/restore kurtarma tatbikatı geçmiş
- [ ] Ekonomi alarm sistemi çalışıyor

## PR #88 review düzeltmesi — gerçek kapsam

Bu paket dil kataloğu ve güvenli patch manifest/plan yardımcılarıdır. CDN downloader/installer, canlı ekonomi alarmı, çalışan otomatik reconnect, yük testi veya backup/restore tatbikatı değildir; yukarıdaki kabul kutuları açık kalır. Oyun içinde doğrulanmadı.

- Manifest gömülü P-256 açık anahtarıyla SHA-256 imzası doğrulanmadan deserialize edilmez ve yama planı üretilemez. Doğrulanan snapshot immutable'dır; en düşük güvenilir sürüm zorunludur. Çevrimdışı imzalama CLI'ı ve anahtar/deploy notları `tools/patch-signing/README.md` içinde.
- Kurulum kökü, traversal/drive/UNC/ADS, link/junction, Windows aygıt adları, aynı uzak yol ve dosya/dizin çakışmaları denetlenir. Yerel case-insensitive duplicate kayıtlar güvenli şekilde tekrar indirmeye düşer.
- Genel paket replay tamponu kapatıldı: eski oturumun item/para mutasyonları yeni oturumda otomatik tekrarlanamaz. Backoff hesabı yardımcıdır; çalışan reconnect döngüsü değildir.
- Kendi sabitlerini doğrulayan sahte ekonomi alarmı/yedek testi kaldırıldı. Gerçek LocalizationManager kaynağındaki 31 TR/EN anahtarı ve format parametreleri okunur.

Yerel doğrulama: 67 .NET testi (imza tahrifi, güvenilmeyen anahtar, sürüm gerilemesi, tehlikeli yollar, büyük/küçük harf duplicate ve gerçek Windows junction dahil), netstandard2.1 build, gerçek gömülü açık anahtarla offline CLI sign/verify geçti. Özel anahtar Git dışında; üretim manifesti/CDN yayını yapılmadı. Unity Editor/IL2CPP/WebGL, gerçek indirme-yükleme-rollback, canlı sunucu ve istemci testi yapılmadı. Gerçek peer IP ve kanal/core yönlendirmesi `UNITY_WEB_RELEASE_GATES.md` uyarınca web yayını öncesinde bekler.
