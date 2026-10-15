# U04 — Unity teknik dilimi

Durum: ağ katmanı review düzeltmesi uygulandı; oyun içinde doğrulanmadı.
Branch: codex/u04-unity-teknik-dilim. Kaynak: docs/UNITY_PVE_PLAN.md.

## Uygulama ve kabul kapıları

Protokol struct'ları, ağ arayüzü ve oyun veri modeli mevcut. .NET testinin geçmesi Unity Editor/PC/Android/WebGL build veya gerçek oyun kabulü değildir.

Claude review: https://github.com/CeyhunOzcorapsiz/M2DEV/pull/82#issuecomment-6194049169

- [x] Mevcut sunucunun libsodium key exchange/challenge/token/stream kodu Unity native plugin'ine bağlandı.
- [x] Gerçek C++ SecureCipher ile parçalı/birleşik bayt ve token reddi çapraz testleri.
- [x] Auth → login key → ayrı şifreli game bağlantısı; varsayılan 11000/11011, yerel fixture testleri.
- [x] Geçit saf bayt köprüsü; TLS'siz yalnız 127.0.0.1; IP/byte limitleri.
- [x] CG/GC header sabitleri üretim tanımlarıyla eşleşiyor; CI çapraz kontrolü eklendi.
- [ ] Unity Editor import ve PC build.
- [ ] PC giriş → hareket → savaş → mühür → loot → relog.
- [ ] Gerçek Android cihaz akışı ve WebGL bağlantısı.

Tamamlanmamış kapılar faz tamamlandı olarak raporlanmaz. Sunucuya şifresiz istemci istisnası eklenmez.

## Yerel doğrulama ve dağıtım

Native plugin MSVC ile vendored libsodium ve gerçek `game/SecureCipher.cpp` kullanılarak derlendi.
`rokin2-unity/Native~/README.md` plugin build/yerleşimi ve test komutlarını açıklar.
Unity C# kütüphanesi .NET Standard 2.1 hedefinde de derlenir; bu Unity Editor build'i değildir.
WebGL transport JS köprüsü eklendi; native static-link ve gerçek browser build'i açık kabul kapısıdır.
Test fixture export'ları normal plugin build'inde kapalıdır.
