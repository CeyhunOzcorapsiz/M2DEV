# Unity web yayını — kapalı kabul kapıları

Kaynak: #82 Claude review @40bb6ab7, 15 Ekim 2026.
Bu belge uygulanmış IP/kanal aktarımı anlamına gelmez. Genel web yayını bu kapılar
tamamlanana kadar kapalı kalır; mevcut geçit yerel geliştirme içindir.

## Güvenli gerçek IP aktarımı

- [ ] Geçidin gerçek peer IP'si yalnız güvenilen yerel bağlantıdan kabul edilir.
- [ ] Seçilen preamble/PROXY benzeri biçim sunucu tarafından kimlik doğrulanır;
  normal TCP istemcisi IP başlığı göndererek IP/GM yetkisini taklit edemez.
- [ ] İmza/nonce/timeout/replay sınırları; secret dosyaya/loga yazılmaz.
- [ ] Reverse proxy kullanılırsa yalnız yapılandırılmış proxy peer'larının gerçek
  IP bilgisi kabul edilir; X-Forwarded-For dış istemciden güvenilmez.
- [ ] Login/IP ban, GM host, aynı IP limiti ve ops audit gerçek IP'yle test edilir.

## Kanal ve çekirdek yönlendirme

- [ ] Kanal 1 (11011), kanal 99 (11991) ve tanımlanmış diğer çekirdekler açık bir
  backend allowlist'inden seçilir; istemci keyfi host/port yönlendiremez.
- [ ] Yönlendirme kaynağı doğrulanmış şifreli sunucu warp/channel cevabıdır.
- [ ] Her yeni çekirdek bağlantısında yeni güvenli el sıkışma; auth key/session
  taşıma sözleşmesi korunur; eski ekonomi mutasyonları tekrar oynatılmaz.
- [ ] Kanal değişimi, private dungeon, relog ve bilinmeyen port reddi gerçek
  browser + sunucuyla test edilir. /game=11011 tek başına yeterli sayılmaz.

Bu iki alan yeni kritik protokol/oturum değişikliği gerektirir; ayrı main tabanlı
PR ve Claude review'ı olmadan üretime açılmaz.
