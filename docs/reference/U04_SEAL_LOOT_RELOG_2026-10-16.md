# U04 — gerçek PC mühür, ganimet ve iki yeniden giriş kabulü

**Sonraki review notu:** Claude `a831204d` socket değişikliğini engelleyici
buldu; bu teslim onaylanmadı. Dinleme/ilan ayrımı ve normal localhost giriş
kanıtı [ayrı düzeltme raporundadır](U04_BIND_ADDRESS_REVIEW_FIX_2026-10-16.md).
Aşağıdaki sonuçlar çalıştırıldığı andaki tarihsel kabul kapsamıdır.

Dal: `codex/u04-pc-scene`. Claude'un onayladığı `5893ad23` sonrasında,
fixture DB ayrımı `44d95b4b` ile ayrı teslim edildi. Bu paket onun devamıdır;
Actions, push ve PR kullanılmadı. Yeni mekanik/denge eklenmedi; mevcut
sunucu paketlerinin Unity tüketimi ve yerel kabul araçları düzeltildi.
Sunucunun ortak soket kodu değiştiği için **[KRİTİK], Claude yerel review bekliyor**.
Migration veya üretim DB şeması değişmedi.

## Düzeltmeler

- Mühür kasası/ekipman sözlüklerinin hücre anahtarı `byte` yerine `ushort`:
  0 ve 256 artık aynı hücreyi temsil etmiyor.
- Üretim `GC 0x0361` mühür cevabı ve `GC 0x0371` motor durumu tam boyutla
  okunuyor; kopmada motor durumu temizleniyor. Yerel/iyimser eşya taşıma yok.
- Mevcut `CG 0x0402` beceri ve `CG 0x0370` Tempo girdisi tipli gönderiliyor;
  beceriden önce sunucu hedefi seçiliyor. Dünya oturumu dışında gönderim yok.
  Sunucunun el sıkışma/şifrelemesi ve protokol sözleşmesi değişmedi.
- İzole runtime, kurulu dosyaların kopyasına güncel tracked prototipleri
  uygular. Kurulu eski mühürler mevcuttu; yeni başlangıç prototipleri eksikti.
  SQL `inventory_layout` yalnız statik meta verisi olarak aktarılır; oyuncu
  tabloları yine kopyalanmaz. Testte dört envanter sayfası doğrulandı.
- Windows/Linux soket kodundaki zorunlu `INADDR_ANY` kaldırıldı; yapılandırılmış
  IPv4 adresi kullanılır, geçersiz adres hata verir. Windows'ta yalnız
  `BIND_IP` yazmak daha önce yeterli değildi. İzole runtime'ın CONFIG ve SQL
  ayarları loopback'e yönelir; asıl kurulum dosyaları değiştirilmez.
- Görsel kontrol sırasında relog'dan kalan yanlış “bağlantı kapandı” mesajı
  bulundu; yeni bağlantı ve InGame durumunda yenilenir. Bu son metin düzeltmesi
  derlendi; aşağıdaki ekran kaydı düzeltmeden öncedir.

## Gerçek sunucu denemeleri

Windows Unity 6000.0.85f1, üretim native libsodium plugin'i; gerçek game/db ve
ayrı MariaDB 13.0.2 (`127.0.0.1:3307`). Aktör ve gözlemci aynı Windows player
içinde iki bağımsız, şifreli ağ oturumudur. Sahte sunucu paketi enjekte edilmedi.
Native fixture export'u yalnız test/seeding DLL'sinde; player DLL'sinde yoktur.

| Kanıt | İlk deneme | Loopback düzeltmesi sonrası son deneme |
|---|---|---|
| Run ID | `6b2a8c1c6eb63bfad63dbbe2` | `3b45310957a536b01f8c1347` |
| Son UTC | 2026-10-16 13:58:53 | 2026-10-16 14:06:18 |
| Test hesap/oyuncu ID | 28 / 29 | 30 / 31 |
| Aktör / gözlemci VID | 2963 / 2962 | 2949 / 2948 |
| PvE hedef VID | 237 | 2 |
| Sunucudan gelen toplam hedef hasarı | 1347 | 1347 |
| Tempo sonrası, yeni normal saldırı olmadan hasar | 72 | 72 |
| Başarılı yeniden giriş | 2 | 2 |
| Yeni aktör VID'leri | 2964, 2965 | 2950, 2951 |

Son denemede doğrulananlar:

1. DS kasa hücresi 256'da `1205000`, hücre 0'da `205001` sentinel'i birlikte
   görüldü. Takma → çıkarma → yeniden takma GC envanter snapshot'ı ve motor
   durumuyla doğrulandı. Tek çekirdek kaldı; sentinel değişmedi. Takılı mühür
   istemciye INVENTORY hücre **212** olarak gelir; DS hücre 0 değildir.
2. MOVE/WAIT iki normal adımda gözlemciye sunucudan yayınlandı.
3. Öğrenilmiş beceri 1 gerçek `CG_USE_SKILL` ile kullanıldı. Motor zaman
   penceresi `GC_STATE` ile açıldı; zamanlama üretim `emblem_rules.h` dosyasından
   alındı. Tempo girdisinden sonra stack ve pozitif hasar birlikte geldi.
4. Canlı PvE yaratığı öldü; `27001` yer eşyasının sahipliği aktöre verildi.
   Gözlemci **146**, aktör **176** birim uzaktaydı. Gözlemcinin toplama isteği
   envanteri artırmadı ve eşya yerde kaldı; aktörün isteği envanteri tam 1 artırdı,
   aynı yer eşyası iki istemciden GC ile kaldırıldı.
5. İki relog'da entity, üç eşya penceresi, ganimet ve motor verileri bağlantı
   öncesinde temizlendi. Her giriş yeni auth ve game şifreli oturumuyla yapıldı;
   çekirdek, sentinel ve ganimet sayısı korundu, eski istek yeniden oynatılmadı.
6. Sonraki dinleme kontrolünde DB/game/auth/P2P için
   `19000/21000/21011/22000/22011` adreslerinin tamamı **127.0.0.1** idi.

Kontrollü test koşulları: yalnız runtime KOPYASINDA mob 101/171 HP=1200;
limit drop grubuyla bir küçük kırmızı iksir düşürülür. Kendi yeni test
karakterine mühür ve üretim C++ `TPlayerSkill` boyutuyla beceri blob'u eklenir.
Ana kurulumun mob/drop dosyaları veya normal oyuncu eşyaları değiştirilmez.
Bu denge, normal ilerleme ve üretim drop oranlarının kabulü değildir.

## Kalıcılık ve güvenlik

İki relog tek başına disk yazma kanıtı sayılmadı. İlk denemeden sonra DB'nin
normal 300 saniyelik item cache flush'ı beklendi. SQL'de oyuncu 28 için:

| Item ID | Vnum | Window | Pos | Count |
|---|---|---|---|---|
| 1000056 | 1205000 | EQUIPMENT | 32 | 1 |
| 1000057 | 205001 | DRAGON_SOUL_INVENTORY | 0 | 1 |
| 10000049 | 27001 | INVENTORY | 18 | 1 |

Ardından yalnız izole çekirdekler yeni loopback binary'leriyle yeniden açıldı.
Son denemenin SQL kontrolü eşlik eden JSON kaydında tutulur. Hesaplar 28–31
sonunda BLOCK doğrulandı. Normal 3306 DB'sinde hesap/karakter sayısı 24/24;
asıl 1/2 hesapları OK, eski 23/24 BLOCK kaldı. Eski kayıtlar silinmedi:
[ayrı temizlik planı](U04_TEST_ISOLATION_2026-10-16.md).

Son SQL kontrolü: oyuncu 30'un `1000060` çekirdeği EQUIPMENT/32/count=1;
`1000061` sentinel'i DS/0/count=1; `10000082` iksiri INVENTORY/18/count=1.
Kontrolden sonra yalnız runtime manifestindeki PID + exe yolu doğrulanan
game/auth/db süreçleri durduruldu; 3306 ve loopback'teki 3307 MariaDB süreçleri
korundu. Test portlarında oyun çekirdeği bırakılmadı. Test verileri inceleme
için duruyor; özel yama imzalama anahtarı ve diğer build/worktree'ler silinmedi.

## Yerel doğrulama ve kalan kapılar

- 123 .NET test: geçti, atlanan yok. İlk çalıştırmada fixture DLL arama yolu
  eksikti ve testler başarısız oldu; PATH test DLL klasörüne yöneltilince tamamı geçti.
- .NET Standard 2.1: 0 hata/uyarı.
- C++ üretim paket boyutu ve header çapraz testleri: 2/2 geçti.
- Python fixture/izolasyon/kanıt güvenlik testleri: 16 geçti.
- Unity PlayMode sahne bağlama: 3/3 geçti.
- Windows PC build: geçti. İlk yeniden derlemede 71 mevcut nullable uyarısı;
  sonraki artımlı build 0 hata/uyarı. Bunlar tüm uyarıların giderildiği iddiası değildir.
- Güncel MSVC game + db: geçti; yerel build logunda derleme hatası/uyarısı yok.
- Linux game/db derlemesi bu ortamda çalıştırılmadı; Actions kapalı kaldı.
- Game syserr boş. DB başlangıcında boş TABLE_POSTFIX ve bilerek kopyalanmayan
  boş GM tabloları için hata seviyeli eski loglar var; tüm sunucu logları “temiz” denmez.
- Ekran görüntüsü incelendi: temsili düzlem/kapsüller ve teşhis panelidir.
  Gerçek harita/model/animasyon, mühür VFX çizimi, yeni mühür UI'ı, klavye/fare
  uçtan uca kullanım, üretim içerik akışı ve zindan kabulü **yapılmadı**.
- İki kullanıcının eş zamanlı aynı loot için yarışı, dolu envanter/parti/bağlantı
  kopması varyantları ayrıca açık. Buradaki test sahiplik ve tek başarılı pickup içindir.
- Android, WebGL, kanal 99 ve güvenli gerçek IP aktarımı açık.
- **U04 tamamlanmadı; Claude yerel review ve kalan faz kapıları beklenir.**

Yerel ham kanıtlar: `build/unity-live/runs/<run-id>/live-result.json`,
`fixtures.json`, `live-scene.png`; derleme/test logları `build/unity-live/`
ve `build/unity-pc/` içinde. Şifre veya özel anahtar bu raporda bulunmaz.
Taşınabilir sonuç özeti: `U04_SEAL_LOOT_RELOG_2026-10-16.json`.

## Ana klasörün durumu

Salt okunur kontrolde `C:\Users\Ceyhun\Desktop\M2DEV`, hâlâ
`codex/u10-global-hazirlik` / `4ad7bff282b9991538659a4d652551705a9641db`
üzerinde; tracked değişikliği yok. Bu eski hazırlık dalı U10'un bittiği veya
bu U04 tesliminin ana klasöre kurulduğu anlamına gelmez. Dal değiştirilmedi,
kullanıcı dosyaları/önceki worktree'ler korunuyor. Bu teslim ayrı mevcut
`build/unity-content-plan` çalışma kopyasındadır.
