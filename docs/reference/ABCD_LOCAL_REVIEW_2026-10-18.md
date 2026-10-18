# A–D yerel paket denetimi — 18 Ekim 2026

## Sonuç ve kapsam

**“A–D'nin tamamı bitti ve çalışıyor” sonucu doğrulanmadı.** 15 yerel dalın
main'e göre değişiklikleri, ilgili istemci/sunucu bağlantıları ve geliştirici
günlüğündeki iddialar incelendi. Bu bir oyun içi kabul veya bütün satırların
eksiksiz denetlendiği onayı değildir. Aşağıdaki açıklar kapanmadan paketler
canlıya hazır sayılmamalıdır.

GitHub/Actions kullanılmadı; push, PR veya merge yapılmadı. Unity duruyor.
Main `ffc1b5c6` değişmedi. Masaüstü klasörü inceleme başlangıcında main değil,
`codex/content-portals-wave-defense` / `580c0228` idi; aynı dalda bırakıldı.
Video, build-overhaul ve seal_loadouts.json üzerinde işlem yapılmadı.

Paketler tek birleşik sürüm değil: son geçit dalı main üzerine yalnız iki
özellik/doküman commit'i taşıyordu. Grafik → keşif → karakter araçları →
canavar rehberi → topluluk dalları ise eski bir zincir içeriyor. Dolayısıyla
bir daldaki derleme diğer paketlerin birlikte çalıştığını kanıtlamaz.

## Bu turda düzeltilenler

1. **Karakter silme:** isim onayı ile kod gönderimi arasında karakter değişince
   başka karakterin silinme riski. Onay artık slot + karakter ID + isme bağlı;
   gönderimden hemen önce tekrar kontrol ediliyor.
2. **Genel sohbet:** yeni sekmeli yapı ana ChatSet'i oluşturmadan yapılandırıyordu.
   Genel dahil beş sekme de oluşturuluyor.
3. **Yükleme:** yüklenemeyen resmin sıfır boyutuyla bölme hatası önlendi.
4. **Keşif:** açık ticaret/depo/pazar ve diğer CanWarp/IsHack koşulları eklendi.
   Ham koordinatla özel/zindan/test alanlarına atlama kapatıldı; mevcut NPC ve
   GM paneli kullanılmalı. Uptime'ın kalıcı quest flag'e yazılması kaldırıldı;
   yeni anahtar UTC epoch saniyesi kullanıyor, yalnız başarılı WarpSet sonrası
   bekleme süresi yazılıyor. Eski uptime anahtarı okunmuyor.
5. **Ölüm analizi [KRİTİK]:** `Py_BuildValue("(siisO)", ... int ...)` sayıyı
   `char*` olarak yorumluyordu. Format `siiKN` oldu; toplam hasar 64 bit,
   liste referansı N ile devrediliyor. Hedefteki canavar saldırgan diye
   uydurulmuyor: mevcut paket saldırganı taşımadığından bilinmeyen gösteriliyor.
6. **DPS:** hasar toplamı, iki saniyelik toplam ve zirve 64 bit oldu; Python'a
   signed int daraltması kaldırıldı. Duraklatma yeni vuruşla açılmıyor; gerçek
   savaş zamanı duraklatmada da güncelleniyor.
7. **Kozmetik/etkinlik/geçit pencereleri:** olmayan ModernScrollbar importları,
   ModernButton'ın eksik parametreleri ve SetTitle/SetTitleName uyumsuzluğu
   düzeltildi. Mevcut CreateButton fabrikası ve ui.ScrollBar kullanılıyor.
8. **Fotoğraf modu:** önceden görünür pencereler kaydedilip kapanışta yalnız
   onlar geri açılıyor; karakter/envanter de geri geliyor. Yerel düğmelerin
   referansları tutuluyor. Başarısız ekran kaydı artık başarı demiyor.
9. **Yanıltıcı teslim/başarı:** sunucu işlemi olmayan sezon ödülü, kalıcı
   transmog, geçit girişi, dalga ilerletme, lobi oluşturma ve parti ganimet
   değişimi artık başarılı olmuş gibi işaretlenmiyor. Hayali LFG oyuncuları
   kaldırıldı. Yerel JSON, sezon ilerlemesi veya kozmetik sahipliği sayılmıyor.
10. **Gardırop önizlemesi:** canlı karakter değiştirilip native `chr.Refresh()`
    ile geri alınacağı varsayılmıştı; bu fonksiyon boş. Ayrı manken hazır
    olmadığı için bu güvensiz değişiklik durduruldu.
11. **Etkinlik/meslek:** yerel soru ve ritim oyunları alıştırma; takvim taslak
    olarak etiketlendi. Gerçekte verilmeyen balık/cevher “elde edildi” demiyor.

9–11 numaralı düzeltmeler eksik sunucu sistemlerini tamamlamaz. İşlevin henüz
hazır olmadığını doğru gösterir. Bir taslağı yeniden adlandırmak, oyun
mekaniğini bitirmek veya kabul testini geçirmek değildir.

## A–D durum matrisi ve kalan kabul

| Madde | Kodda görülen durum / kalan iş |
|---|---|
| A1 Karakter seçimi | Ekran kodu var; silme hedefi düzeltildi. Dört slot, klavye/kart geçişi ve gerçek hesapla silme iptali oyun içinde bekliyor. |
| A2 Oluşturma/krallık | Ekran ve yerel isim biçimi kontrolü var. “İsim kullanılabilir” mesajı DB benzersizliği kanıtlamaz; ekol kartları sunucuda ekol seçildiği anlamına gelmez. Gerçek oluşturma/ret cevabı bekliyor. |
| A3 Yükleme | İş adımlarına bağlı yüzde ve ipuçları var; resim yokken hata düzeltildi. Yüzde zaman/byte ölçümü değil. Harita geçişi ve eksik asset ekranı bekliyor. |
| A4 43 pencere | Ortak layout dönüştürücüsü var. 43 pencerenin tek tek açılışı, dar ekran, tooltip ve modal etkileşimi doğrulanmadı. |
| B1 Post-process | Gerçek shader/render-target kodu var. MSAA/depth uyumu, alt-tab/reset/yeniden boyut, sampler/FVF durumu ve ayarların gerçek etkisi kabul bekliyor. HLSL'deki brightness bileşeni okunmuyor. |
| B2 Atmosfer | Harita preset'i, kar ve zorla gündüz/gece var. Auto dalı sürekli gündüz seçiyor; saat tabanlı gün/gece döngüsü yok. Fog profili değerlerinin dünyaya uygulanması eksik. |
| B3 LOD | Aktör/isimlik budama var. “Kendi petim” sahiplik yerine 450 birim yakınlıkla seçiliyor. Kalabalık sahnede hedef/parti/pazar erişimi ve FPS ölçümü bekliyor. |
| B4 Telegraph | D3D çizici/API var; bu dalın root scriptlerinde AddTelegraph çağrısı bulunmadı. Boss cast/iptal/hasar zamanlamasıyla sunucu bağlantısı yok. Klasik stilin yanlış birleşmesi, kayan zaman penceresi ve toplam taşması düzeltildi; üretim fonksiyonunun C++ testi geçti. |
| B5 Kamera | 4200 mesafe ve yüksek hedef çerçeveleme kodu var. Geometri çarpışması, boss/normal hedef geçişi ve farklı ekran oranları oyun içinde bekliyor. |
| B6 Merkez şehir | Yalnız DUNYA_01_MERKEZ_SEHIR.md tasarımı. Harita/NPC regen/koordinat/pazar alanı uygulaması yapılmış sayılmaz. |
| C1 1→300 / sandık | Keşif ve sandık değişikliği var. 1→120 matematik simülasyonu 1→300 gerçek oynanış değildir. Tekrarlı karakter açma, sandık içerikleri/antiflag, emekli item ve drop dengesi ayrıca incelenmeli. |
| C2 Geçitler | Bölge/kademe/rün katalogları ve ekran var. Sunucu admission, instance, mutatör, maliyet ve atomik ödül yok; sahte giriş kaydı durduruldu. |
| C3 Savunma | HUD ve yerel sayaç metotları var. Sunucu spawn/hedefleme/kristal/zafer/ödül akışı yok; düğme artık yerelde zafer üretmiyor. |
| C4.1 Takvim | Yerel saati okuyan statik program; sunucu scheduler/aktif bonus kaynağı değil. Taslak diye işaretlendi. |
| C4.2 OX | Yerel soru-cevap alıştırması. Sunucu OX oturumu, katılım, zaman ve ödül doğrulaması yok. |
| C4.3 Meslek | Yerel ritim oyunu/JSON ilerlemesi. Balık/cevher teslimi ve sunucu ustalığı yok; alıştırma diye işaretlendi. |
| D1 Sohbet | Beş ChatSet; Genel oluşturma düzeltildi. Okunmamış sayacı sınırlı geçmişin satır sayısını kullanıyor; dolu geçmişte monoton mesaj sayacı gerekli. |
| D2.1 Unvan | Yerel seçim/önizleme ve JSON var; hak kazanma, sunucu doğrulaması ve diğer oyunculara yayılma yok. |
| D2.2 LFG | Yerel liste ve fısıltı açma vardı. Sahte oyuncular ve yayımlandı iddiası kaldırıldı; ortak sunucu lobi servisi eksik. |
| D2.3 Ganimet | Düğme yalnız yerel metin değiştiriyordu. Sunucu loot sahiplik döngüsü yok; değişti iddiası kaldırıldı. |
| D3.1 Build profili | Sadece vnum ile ilk eşya bulunuyor; aynı tür farklı efsunlu eşya karışabilir. Atomik set değişimi ve vaat edilen 3 saniyelik profil kilidi yok; mevcut sunucu CanEquipNow ve 1,5 saniyelik saldırı/beceri kontrolü ayrıca korunuyor. Kayıtlı slot/kimlik, ret/rollback, mühür paket API'si ayrıca tamamlanmalı. |
| D3.2 DPS | Toplam/rolling taşması ve pause düzeltildi, C++ test geçti. Duraklatılan süre ölçümden çıkarıldı; oyun fazından çıkışta oturum sıfırlanıyor. Kontrollü saatle pause/resume, sayaç sarımı ve reset testleri geçti; gerçek relog kabulü bekliyor. |
| D3.3 Ölüm | Çökmeye yol açan Python formatı düzeltildi. Paket saldırgan taşımıyor; kesin öldüren bilgisi ek protokol ister. Ölüm sonrası darbe geçmişi ve oyun fazı çıkışında özet temizleniyor; eski darbelerin yeni ölüme taşınmadığı test edildi. Beş saniyelik toplam yalnız son 10 darbeyi içeriyor; yoğun hasarda eksik toplam ve özet zamanının ölüm anına sabitlenmesi takip edilmeli. |
| D4.1 Keşif | Warp güvenliği daraltıldı. Hâlâ chat command; ENABLE flag + tipli CG/GC taşıması ve sunucu ret durumunu UI'da gösterme eksik. |
| D4.2 Canavar kartı | Proto API var; drop listesi elle yazılmış CURATED_DROPS. Sunucu drop kaynağıyla eşitlik ve emekli eşya kontrolü gerekli. |
| D4.3 İlerleme rehberi | Seviye bandına göre statik kartlar. Gerçek karakter görev/mühür/ekipman ilerlemesini değerlendirmiyor. Warp ret mesajı doğru yansıtılmalı. |
| D5.1 Gardırop | Katalog var; kalıcı sahiplik/transmog ve ayrı manken yok. Canlı karakteri geri alınamaz değiştirme ve sahte sahiplik engellendi. |
| D5.2 Fotoğraf | Kamera/kayıt yolu mevcut, HUD geri alma düzeltildi. Filtre düğmesi sadece ad değiştiriyordu; artık hazır değil diyor. Native ekran görüntüsü ve kamera testi bekliyor. |
| D5.3 Sezon | Katalog var; varsayılan sahte Tier 4, alınmış ödüller ve JSON otoritesi kaldırıldı. Görev takibi/hesap kaydı/atomik ödül teslimi eksik. |

## Çalıştırılan doğrulamalar

- İlk 15 dal taramasında 121 dosya/dal Python sözdizimi ve ortak UI API
  kontrolü: 41 API bulgusu. Sonraki tarama 134 dosya/dal (paylaşılan dosyalar
  farklı dallarda tekrar sayılır): bu dar kapsamda 0 bulgu. Bu tarama C++
  native modüllerini veya gerçek ekran açılışını doğrulamaz.
- `tools/tests/test_abcd_review.py`: 6 test geçti (silme kimliği, Genel sohbet,
  sahte lobi, geçit ilerlemesi, dalga durumu).
- Kozmetik dalında `tools/tests/test_cosmetic_review.py`: 6 test geçti
  (sunucu onayı olmayan ödül, yerel sahiplik, canlı aktör değişimi,
  fotoğraf pencere geri alma, başarısız kayıt mesajı).
- Keşif dalında `tools/tests/discovery_warp_review.py`: üretim fonksiyonunu
  MSVC ile derleyip fake karakter IO üzerinde çalıştırdı; özel alan, işlem
  kilidi, seviye, cooldown, başarısız warp ve eski timer senaryoları geçti.
- Keşif dalında mevcut yerel CMake konfigürasyonunda `game db` build başarılı.
  İlk deneme MSVC ortamı yüklenmediği için algorithm header'ında durdu;
  vcvars64 ile tekrar başarılı. Bu, tüm flag kombinasyonları testi değildir.
- Karakter araçları dalında `tools/tests/combat_tracker_review.py`: üretim
  tracker C++ kodu, kontrollü saat ve fake dünya ile derlendi/çalıştı;
  6 milyar hasar, rolling DPS, duraklatma, savaş saati ve bilinmeyen saldırgan geçti.
- Değiştirilen dosyalarda `git diff --check` geçti.

Masaüstü istemcisi `codex/char-tools-dps-profiles` / `17ac264c81e4723d09ce87c3b61c574818fbb4be`
üzerinde MSVC 2022 x64 Release, UserInterface hedefiyle başarıyla derlendi.
Bu bağımsız dal tüm A–D paketlerinin entegrasyonu değildir. Gerçek D3D görüntüsü,
login/harita/ödül/iki oyunculu oyun kabulü **bu turda yapılmadı**. Önceki günlüğün “tamamı derlendi” ifadesi
bu raporun doğrulaması yerine geçmez. Çalışan oyuna yeni binary/paket dağıtılmadı.

## Claude yerel review için dal başları

| Dal | Commit |
|---|---|
| codex/gfx-readability-camera | `4fe36b83874814d94a69bc06f6725edcbf69718b` |
| codex/intro-select-screen | `4f040db66f708bcb37856b4c336e8f95f91606a9` |
| codex/intro-loading-screen | `c7926bafd04b99fbb862b4fa8492d453c78dbeba` |
| codex/overhaul-10-chat-tabs | `78869037a26110f5b966bc481570c160f9dd1664` |
| codex/content-discovery-starter | `6c149c42b31fc518b7276f0c5aeff3af26deec8f` |
| codex/char-tools-dps-profiles | `17ac264c81e4723d09ce87c3b61c574818fbb4be` |
| codex/mob-info-journey-guide | `6a9e86d135e416c0fd2c843ecd4265b26d128453` |
| codex/community-titles-lfg | `12922f118e1514cfdc39b0b38c2033906a5eb1a9` |
| codex/cosmetic-wardrobe-photo | `e7f24c4ca237ab2c0492d78a842587cc10a0c7e7` |
| codex/content-wiki-events | `2236f658c5637947017dbfbb25fb22f35af45590` |
| codex/content-portals-wave-defense | `2cc764265d09d62f2c9f4a9761d6e76b4157d0b5` |

Keşif/savaş düzeltmeleri bunları zaten içeren karakter, canavar ve topluluk
dallarına da cherry-pick edildi. Bunlar yerel review başlarıdır; yeni zincirli
PR açılmadı ve geçmiş rewrite edilmedi. Birleştirme sırasında aynı düzeltme
commit'leri tekrar uygulanmamalı.

## Devam sırası

1. Güvenlik ve çökme düzeltmelerinin Claude review'ı; özellikle keşif,
   Python C API ve eşya profilinin sunucu kilidi.
2. Mevcut paketlerin kaynak bütünleştirmesi ve kısayol çakışmalarının çözümü:
   F10 farklı dallarda battlepass/takvim/geçit, O mühür/OX, K sözleşme/gardırop.
   GitHub Actions kullanılmadan tek gerçek masaüstü build ve açılış testi.
3. Önce hazır sistemlerin oyun içi hataları: login, envanter, mühür, zindan.
   Yeni şemalar ve sahte ödül katalogları canlı ekonomi olarak açılmamalı.
4. Eksik yeni içerikler ayrı kabul dilimleriyle: typed CG/GC, sunucu durumu,
   migration/atomik kayıt, gerçek ödül, relog/retry ve iki istemci testi.
   Bu işler kısa bir UI düzeltmesi değildir; yukarıdaki satırlar kapanmadan
   A–D için toplu “tamamlandı” işareti verilmemeli.

## İstemci derleme kanıtı ve ek takipler (devam turu)

- Çıktı: `build/client-review/bin/Release/Metin2_Release.exe`.
  SHA256: `382d830818011d54ea4acaae6b97775ded695d0c82b4a7b6368dd379f8bc3932`.
  Günlük: `build/client-review-build.log`; işlem çıkışı 0.
  Python/zlib bağımlılıklarının PDB dosyaları için LNK4099 uyarıları var;
  bunlar hata ayıklama sembolleriyle ilgili, bağlantıyı engellemedi.
- İlk CMake denemesi sparse checkout'ta vendor/buildtool olmadığı için durdu.
  Depoda kayıtlı vendor, extern ve buildtool bu çalışma kopyasına alındıktan
  sonra yapılandırma ve derleme geçti. Kaynak derleme hatası diye sayılmadı.
- Üretim C++ koduyla `combat_tracker_review.py` ve
  `damage_aggregation_review.py` yeniden geçti. Klasik hasar ayrı kalıyor;
  birleştirme ilk darbeden itibaren 100 ms ile sınırlı, DWORD taşmasında
  darbeler ayrı tutuluyor.
- Ek açık bulgu: Locale_inc.h, PERFORMANCE_CROWD ve GRAPHICS_READABILITY
  flag'lerini CMake OFF olsa bile yeniden tanımlıyor. COMBAT_TRACKER da
  header'da zorunlu açık; kapalı/açık derleme sözleşmesi tamamlanmalı.
- Yeni exe ana oyun klasörüne kopyalanmadı; mevcut çalışan kurulum korunuyor.
