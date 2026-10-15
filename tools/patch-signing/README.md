# Çevrimdışı manifest imzalama

PR #88 yalnız güvenli manifest/plan doğrulama temelidir. CDN indirme, staging, atomik dosya değişimi ve rollback henüz uygulanmadı. Otomatik patch yayını açılmaz. Unity Mono/IL2CPP/WebGL üzerinde P-256 doğrulaması ayrıca denenmelidir; desteklenmiyorsa işlem hata verir, imzasız manifest kabul edilmez.

Manifest JSON alanları `version`, `files`; dosya alanları `path`, `size`, `sha256`. İmza, JSON'un **tam UTF-8 baytları** üzerinde ECDSA P-256 + SHA-256, 64 bayt IEEE P1363 biçimidir. İmzadan sonra whitespace dahil JSON değiştirilmez. Ayrık `.sig` binary dosyadır. İstemci `VerifySignedManifest` içinde gömülü SubjectPublicKeyInfo anahtarını kullanır; CDN'den gelen anahtara güvenmez. Asgari sürüm son güvenilir kurulu sürümden gelmelidir; internet manifestinin kendi sürümüne göre belirlenmez.

.NET 9 CLI:

```text
dotnet run --project tools/patch-signing -- create-key <özel.pkcs8>
dotnet run --project tools/patch-signing -- sign <özel.pkcs8> <manifest.json> <manifest.sig>
dotnet run --project tools/patch-signing -- verify <manifest.json> <manifest.sig> <kurulum-kökü> <asgari-sürüm>
```

Yeni anahtar üretimi mevcut dosyanın üstüne yazmaz. Açık anahtar çıktısı doğrulanıp istemciye gömülmeli ve güvenilir istemci dağıtımıyla yayımlanmalıdır. Özel anahtar istemciye, Git'e, CI loglarına veya CDN'e konmaz. Üretim imzalama çevrimdışı yapılır; CI testleri her çalışmada geçici test anahtarları üretir.

Bu düzeltmede üretilen ilk özel anahtar yalnız yerel inceleme worktree'sinin Git tarafından dışlanan `build/release-signing/manifest-private.pkcs8` dosyasındadır. Windows erişimi yalnız mevcut kullanıcıya sınırlandı. **Bu worktree arşivlenmeden/silinmeden önce şifreli yedeği alınmalıdır; Git bu dosyayı kurtaramaz.** Anahtar kaybolursa yeni açık anahtar güvenilir bir istemci dağıtımıyla değiştirilmeden yeni imzalar doğrulanmaz. Henüz üretim manifesti yayımlanmadı; yerel fixture sürümü 0.0.0'dır.

Yama planı yalnız immutable `VerifiedPatchManifest` kabul eder. Yollar kurulum kökünde doğrulanır; `..`, köklü/UNC/drive/ADS, Windows aygıt adları, link/junction, uzaktan yinelenen dosya adları ve dosya/dizin çakışmaları reddedilir. Yerel dosya listesinde büyük/küçük harfle çakışan kayıtlar bozuk sayılır ve ilgili dosya yeniden indirme planına girer. Mevcut yerel hash listesi dosyaların gerçekten sağlam olduğunu kanıtlamaz: downloader yazılınca yerel dosya hash taraması ve yeniden doğrulama zorunludur. Dosya yazımı hemen öncesinde link kontrolü ve handle üzerinden güvenli açılış gerekir; mevcut plan kontrolü tek başına TOCTOU korumalı bir installer değildir.
