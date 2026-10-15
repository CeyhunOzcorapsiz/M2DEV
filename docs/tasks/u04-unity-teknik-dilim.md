# U04 — Unity teknik dilimi

Durum: review düzeltmesi sürüyor; oyun içinde doğrulanmadı.
Branch: codex/u04-unity-teknik-dilim. Kaynak: docs/UNITY_PVE_PLAN.md.

## Uygulama ve kabul kapıları

Protokol struct'ları, ağ arayüzü ve oyun veri modeli mevcut. .NET testinin geçmesi Unity Editor/PC/Android/WebGL build veya gerçek oyun kabulü değildir.

Claude review: https://github.com/CeyhunOzcorapsiz/M2DEV/pull/82#issuecomment-6194049169

- [ ] Mevcut sunucunun libsodium key exchange/challenge/token/stream akışı ile uyum.
- [ ] Gerçek C++ SecureCipher ile parçalı/birleşik bayt çapraz testleri.
- [ ] Auth 11000 → login key → ayrı şifreli game 11011 bağlantısı.
- [ ] Geçit saf bayt köprüsü; TLS'siz yalnız 127.0.0.1; IP/byte limitleri.
- [ ] CG/GC header sabitleri üretim tanımlarıyla eşleşiyor.
- [ ] Unity Editor import ve PC build.
- [ ] PC giriş → hareket → savaş → mühür → loot → relog.
- [ ] Gerçek Android cihaz akışı ve WebGL bağlantısı.

Tamamlanmamış kapılar faz tamamlandı olarak raporlanmaz. Sunucuya şifresiz istemci istisnası eklenmez.
