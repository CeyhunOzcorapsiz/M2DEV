# U04 — gerçek yerel sunucuyla PC kabulü, 16 Ekim 2026

## Sonuç ve inceleme kapsamı

**Windows Unity player ile gerçek auth → karakter seçimi → dünya → hareket →
durma → normal PvE saldırısı geçti.** Bir saldırıda sunucudan hedefe ait **85
hasar** alındı. Bu, U04'ün dar PC kabulüdür; bütün U04 veya U10 tamamlandı değildir.

İnceleme dalı: `codex/u04-pc-scene`. Çalışma kopyası:
`C:/Users/Ceyhun/.codex/worktrees/e656/M2DEV/build/unity-content-plan`.
Önceki incelenmiş head `97a3167b9681a167681c47e398d564304ba011eb`;
yerel main referansı `bff772668e3bdfe62cd34b04cdb834ac6e2e20bf` (#91).
Bu tur fetch/GitHub işlemi yapılmadı; referans uzak deponun anlık durumu iddiası değildir.

**[KRİTİK] Yeni quest paketleme ve CG::TARGET bağlantısı ayrıca Claude yerel
review'ı bekler.** `97a3167b` onayı yeni değişikliklerin onayı sayılmaz. Actions
kotası dolu olduğundan test ve commit yereldir; push/PR/dispatch/rerun yapılmadı.

## Gerçek test kanıtı

- UTC: `2026-10-16T12:45:25.3357839Z` (Türkiye 15:45).
- Run ID: `c0e6dbf5302c81e15953a0d2`.
- Ham sonuç: [U04_LIVE_ACCEPTANCE_2026-10-16.json](U04_LIVE_ACCEPTANCE_2026-10-16.json).
- Yerel PNG: `build/unity-live/runs/c0e6dbf5302c81e15953a0d2/live-scene.png`.
- İstemci: Unity `6000.0.85f1`, Windows x64, Direct3D 11, RTX 4050 Laptop GPU,
  1280×720, üretim native şifreleme plugin'i; fixture export'ları kapalı.
- Sunucu: bu çalışma kopyasından MSVC Release `game` + `db`; gerçek MariaDB
  `13.0.2`, mevcut yerel veri/haritalar ve başlangıç quest'leri. Auth `11000`,
  channel 1 `11011`, DB core `9000`; istemciler yalnız loopback'e bağlandı.
- Bir Windows player içinde iki bağımsız şifreli bağlantı/engine kullanıldı.
  İkinci engine oyuncunun hareketini sunucudan doğrulayan gözlemcidir; ikinci
  ayrı Windows uygulaması veya elle klavye testi değildir.
- İki yeni GM olmayan hesap/karakter: hesap/oyuncu `23` ve `24`. Mevcut admin/test
  hesabına giriş yapılmadı, şifre değiştirilmedi. Araç GM/eşya/yang vermedi;
  mevcut login quest'leri bu test hesaplarına kendi normal başlangıç ödüllerini verdi.

| Kapı | Gerçek sonuç |
|---|---|
| Şifreli auth → game | Her iki engine: Connecting → Connected → LoggingIn → Connecting → LoggingIn |
| Karakter seçimi | Her iki engine: CharacterSelect → EnteringGame → InGame, gerçek slot 0 |
| Dünya | Oyuncu VID `65374`, gözlemci `65373`, sahnede 268 entity görseli |
| Hareket | `(957407,247771)` → `(957467,247771)`; gözlemci aynı koordinatlı GC MOVE aldı |
| Durma | Aynı VID/koordinatlı GC WAIT gözlemciden doğrulandı |
| Savaş | Hedef VID `11957`, normal mob; 1 saldırı isteği, hedefe ait pozitif GC hasarı `85` |
| Bağlantı | Başarı kaydı alınırken iki engine de InGame; kopma nedeni boş |
| Sonlandırma | Test uygulaması kapandı; iki hesap BLOCK durumuna getirildi ve DB'den doğrulandı |

Sunucu `syslog.log` saat `15:45:24.635`:
`ATTACK: victim=Hungry Stray Dog charType=0` ve
`CalcMeleeDamage RESULT: atk=95 def=10 dam=85`.
JSON'daki 85, istemci tarafından tahmin edilmez; seçilen hedef için gelen GC
hasarları toplanır. PNG'deki son mesaj oyuncunun aldığı karşı saldırı hasarını
gösterebilir; 85 hasarın kanıtı JSON ve eşleşen sunucu kaydıdır.
Gelen/giden hasarın ayrı HUD/DPS sunumu bu kabulün kapsamında ölçülmedi.

### Değişen dosyalar ve bulunan gerçek hatalar

1. `m2dev-server-src/src/game/questpc.cpp`: `SendQuestInfoPakcet`, header'ı buf'a
   yazdıktan sonra yalnız yerel `qi.length` alanını artırıyordu. Tel üzerindeki
   uzunluk 7 kalıyor, quest payload'ı sonraki paket başlığı gibi okunabiliyordu.
   İlk denemelerde giriş sonrası kopma veya devam eden paketin okunamaması görüldü.
   Artık payload önce hazırlanıyor, son uzunlukla header yazılıyor. Sabit metin
   alanları sıfır dolduruluyor; `std::string::reserve` ardından belirsiz kuyruk
   belleğini gönderen eski yazım kaldırıldı. Header/alan boyutu değişmedi.
2. `CombatSystem.cs`, `CombatPackets.cs`, `CGHeaders.cs`: sunucu, mob hasarını
   saldırganın sunucudaki hedefi eşleşince gönderiyor. Unity yalnız ATTACK
   gönderiyordu. Gerçek testte sunucu mob'u öldürdü, istemciye hedef hasarı
   ulaşmadığı için test haklı olarak başarısız oldu. Mevcut `CG::TARGET=0x0A01`,
   8 byte paket artık ATTACK'ten önce aynı şifreli kuyruğa gönderiliyor.
   Sunucunun hasar/mesafe/yetki kontrolleri değiştirilmedi.
3. `GameEngine.cs`, `SecureNetworkClient.cs`: kopma nedeni okunabilir; yeni
   bağlantıda temizlenir. Ağ hataları yalnız exception türünü içerir; paket
   gövdesi, şifre veya anahtar loglanmaz.
4. `LiveAcceptanceRunner.cs`, `TechnicalSliceBootstrap.cs`, `tools/unity/`:
   açık `--rokin-live` anahtarıyla gerçek sunucu denemesi, sınırlı normal yaklaşma,
   ikinci engine'den MOVE/WAIT kanıtı ve hedefe ait hasar. Normal kullanıcı
   girişinde otomatik hesap/işlem yoktur. Şifreler dosyaya yazılmaz.
   Test sonuçları benzersiz run ID ile ayrı klasörlerde saklanır. Windows Unity
   bazen başarısız senaryoda da çıkış kodu 0 verdiği için launcher taze JSON'u
   ve tüm kapıları doğrular. Eski/eksik/başarısız JSON başarı sayılmaz.

İlk MOVE/WAIT gözlemcisi `Entity.Movement` üzerinden WAIT arıyordu; WAIT bu alanı
doğru biçimde temizlediği için testteki bu hata da giderildi. Artık gerçek çözülen
GC paketleri izleniyor. Eski başarısız kayıtlar `build/unity-live/` ve `runs/`
altında tutuldu: durma/kopma, uzaklaşan mob, soğuk açılış zaman aşımı ve hedef
seçimi eksikliği denemeleri başarı diye yeniden etiketlenmedi.

## Yerel doğrulamalar

| Kontrol | Sonuç |
|---|---|
| MSVC Release game + db | Başarılı; `build/unity-live/server-build.log`, son link `server-rebuild.log` |
| .NET protokol/oturum/oyun | 118 geçti, 0 başarısız, 0 atlanan; `build/unity-live/dotnet-results/u04-local.trx` |
| .NET Standard 2.1 | Başarılı, 0 uyarı/hata |
| C++ wire + header eşleşmesi | 2 CTest geçti; üretim TARGET header/boyut/VID offset'i kontrol edildi |
| Unity PlayMode | 3 sahne testi geçti; sentetik görsel bağlama testleridir |
| Windows player build | Başarılı, 0 hata, 69 uyarı; `build/unity-pc/build-result.txt` ve `build.log` |
| Test kanıtı denetimi | 4 Python testi geçti; sıfır exit + başarısız/eski/eksik kanıt ve eksik hasar reddedilir |
| Gerçek PC akışı | Yukarıdaki run ile giriş → seçim → hareket → durma → hasar geçti |

Yeni bağlantı/target gönderimi için testler oyun fazından önce ve kopmadan sonra
iki paketin de gönderilmemesini kontrol eder. Yalnız eski paket sayıları değil,
TARGET → ATTACK sırası, boyut ve hedef VID de doğrulanır.

Yeni sunucu ilk açılışında 30–48 saniyelik `heart_idle` gecikmeleri görüldü;
ilk deneme port dinlese de dünya hazır olmadığı için 30 saniyelik world-entry
süresini aştı. Kabul koşusu harita açılışı tamamlandıktan sonra yapıldı. Bu açılış
performansı çözülmüş sayılmaz. DB logundaki eski `TABLE_POSTFIX ... default`
başlangıç mesajı ve test çekirdeği yeniden başlatılırken oluşan peer bağlantı
kesilme kayıtları temizlenmedi. Son başarılı oyun koşusu sırasında yeni syserr
kaydı görülmedi; bütün logların hatasız olduğu iddia edilmez.

### Build kimliği: SHA-256

Sunucu, incelenmiş parent `97a3167b` üzerine bu teslimin kaynak düzeltmeleriyle
derlendi; gömülü git version alanı build anındaki çalışma kopyasını gösterir.

| Dosya | SHA-256 |
|---|---|
| `build/server-live/bin/game.exe` | `F074BB1CF2CE5FCCFF9F6E62591FEAD60E2295FCA5523487F311DFC51EFF1388` |
| `build/server-live/bin/db.exe` | `FE8585CCCAE16B80C3DFA71E58F1F0F8A017B3E0F0F8B5C96069006B6E410FDA` |
| PC `Managed/Rokin2.Client.dll` | `F0D2D01E6805B35B8767D39C4B1037C3C861B0C06287AF07B32F72E049AA2A19` |
| PC `Managed/Rokin2.TechnicalSlice.dll` | `14CA89DE96302D0FE31E42E482F50F1F4006E08B299DE87BF4403F4938A88C65` |
| PC üretim `rokin2_crypto.dll` | `DC1B03B35A3DE8E3FF952AE9A250BEAA18D7B6E872F2153B7FBC13C44C1C39B4` |
| Ham sonuç JSON | `7F6CBCE87EB4733DAF89DCCA1EB37DC746204AB4141D95801ED032DE0D126F1F` |
| Yerel PNG | `279B445E231ECF402A3D81E3C35981A058C38EAD3839EBEADC5EC84CA75C744C` |

Sunucu flag'leri yerel eski çalışır kurulumun cache'inden alındı. Açık:
ACCOUNT_STORAGE, ACHIEVEMENTS, ATTR_REFINE, AUTO_RECONNECT, BASE_LOOT,
CHANNEL_CHANGE, CONTRACTS, CRAFT_ROUTE, DUNGEON_FLOW, EMBLEM_V2,
INVENTORY_OVERHAUL, INVENTORY_SORT, MAILBOX, MARKET_HISTORY,
MASTERY_INSCRIPTION, MATERIAL_STORAGE, MEMORIES, OFFLINE_SHOP_TRANSACTIONS,
PLAYER_SAVE_SESSION_GUARD, PVE_ONLY, SEAL_DROPS, SEAL_VAULT, SHOUT_GUARD,
SKILL_MARKS (`ENABLE_` önekleriyle). STARTER_FLOW, DEV_TEST_LAB ve ASAN kapalı.
Bu derlemede bütün flag'lerin oyun kabulü yapılmış değildir.

## Migration, dağıtım ve açık kapılar

Migration/şema değişikliği yok. Yeni normal test hesapları ID 3–24 denetim için
tutuldu; tamamının BLOCK olduğu, mevcut ID 1/2 hesaplarının OK kaldığı sorguyla
doğrulandı. Parola okunmadı/değiştirilmedi. MariaDB migration zinciri, Linux CI ve
legacy istemci/quest derlemesi bu tur çalıştırılmadı.

Ana klasörün kaynak branch'i ve sunucu exe'leri değiştirilmedi. Yerel inceleme
build'i ayrı klasörden, mevcut kurulumun CONFIG/harita/quest verileriyle çalıştı.
Normal `_oyna.bat` bu düzeltmeyi otomatik kullanmış sayılmaz; Claude review'ından
sonra onaylanan kaynak/binary dağıtımı ayrıca yapılmalıdır. İmzalama özel anahtarı
ve diğer çalışma kopyaları korunmuştur.

Kabul sonrasında yalnız bu test için açılan auth/game/DB çekirdekleri, PID ve exe
yolu doğrulanarak kapatıldı; yerel MariaDB açık kaldı. Son log kopyaları
`build/unity-live/final-server-logs/`, süreç kaydı `server-processes.json` içindedir.

Henüz yapılmamış elle/oyun kabulü:

- [ ] Tuş/fare giriş akışı, şifre göster/gizle, yanlış şifre ve yüklemede iptal.
- [ ] Gerçek terrain, collision/navmesh, karakter model/animasyon, combo ve beceri.
- [ ] Mühür/rün takma ve savaş etkisi; slot snapshot'ı, zindan/boss akışı.
- [ ] Loot, sahiplik/dolu envanter/iki oyuncu yarışı; relog ve kalıcı veri kıyası.
- [ ] Kanal 99/kanal değişimi; Android/WebGL ve güvenli gerçek IP aktarımı.
- [ ] Tam flag matrisi, MariaDB 11.8 migration, yük/uzun süre testi ve açılış performansı.

Bu kapılar ve Claude faz sonu review'ı bitmeden U04 tamamlandı/U05'e geçildi denmez.

## Ana klasördeki U10 dalı

`C:/Users/Ceyhun/Desktop/M2DEV` hâlâ `codex/u10-global-hazirlik` dalında,
HEAD **`4ad7bff282b9991538659a4d652551705a9641db`**.
Takip edilen kaynak değişikliği yok. Korunan üç untracked giriş:

- `Nihor2 - Chronicles of Jinteia 2026-10-08 17-27-34.mp4`
- `build-overhaul/`
- `m2dev-client/config/seal_loadouts.json`

Yerel `origin/main...HEAD` sayımı **43 / 7**; ortak taban `e39d0331`.
Bu, yedi bekleyen bağımsız özellik değildir: eski dal U04–U10 başlangıç
commit'lerinin zinciridir. U05 (`67aaf0be`) ve U06 (`56fad856`) yamaları main'de
eşdeğerdir. Diğer dilimlerin incelemede düzeltilen sürümleri de merge geçmişinde
bulunur (U10 #88, ardından #89–#91). `git cherry`'de kalan `+` işaretleri tek
başına “main'de yok” anlamına gelmez; gözden geçirilmiş sürümler farklıdır.

Ana klasördeki eski U10 dokümanının “tamamlandı” ifadesi canlı global kabulü
değildir. Main'de patch imzası, oturum ve ağ düzeltmeleri ilerlemiştir; eski dalı
doğrudan birleştirmek bunları geri götürebilir. Dal switch/reset/rebase edilmedi,
kullanıcının dosyaları silinmedi. Güncel dar çalışma bu rapordaki U04 dalındadır.
