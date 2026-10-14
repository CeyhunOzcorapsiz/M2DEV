# Mühür motoru (Revizyon 05)

Flag: `ENABLE_EMBLEM_V2`, sunucuda ve istemcide varsayılan **OFF**. `ENABLE_SEAL_VAULT` gerektirir; mühürler Mühür Kasası'nın 14 yuvasından okunur.

Flag açıkken eski **Alternative Arts** derlenmez (`service.h`). Arts'ın chat-command kanalı (`art_hud`, `art_vfx`) yerine K3 tipli paketleri gelir. Arts'ın 6 kusuru bu yolla kapanır:
- Yanlış alt sınıf
- Hedef sınırı ve `battle_is_attackable` eksikliği
- Boss çekme
- Sersemletme bağışıklığı
- DoT ve kendi hasarını büyütme
- İşlenmeyen VFX

## Dosyalar

| Dosya | İçerik |
|---|---|
| `common/emblem_rules.h` | Saf kurallar: besleme ölçeği, rezonans, ekol↔beceri eşlemesi, destekler, Siper tavanı, Tempo pencereleri, geometri, yeminler. Birim testli. |
| `common/emblem_packets.h` | CG `0x0370` Input (9 B), GC `0x0371` State (19 B), GC `0x0372` Vfx (20 B), `static_assert` |
| `game/emblem_engine.{h,cpp}` | `CEmblemEngine`: oyuncu başına bellek durumu, kancalar, 250 ms pulse |
| `client .../uiemblemhud.py` | HUD: kaynak, alan, rezonans, yeminler; Tempo zaman çizgisi; Yaşam Akımı kalkan modu |

## Kancalar

| Yer | Çağrı |
|---|---|
| `UseSkill`: SP maliyeti hesaplandıktan sonra | `ModifyCast` → yalnız `iNeededSP` |
| `UseSkill`: bekleme süresi hesaplandıktan sonra | `ModifyCast` → yalnız `iCooltimeMs` |
| `UseSkill`: kabul edilmiş ve ödenmiş cast'ten sonra | `OnSkillCast` |
| `CHARACTER::Damage` | Oyuncu → mob: `OnDealDamage`. Mob → oyuncu: `OnTakeDamage`. PvP yolu yok. |
| `Dead` | `Clear`: alanlar, işaretler, yükler |
| `Destroy`: logout ve warp | `Remove` |
| Entergame; kasa tak/çıkar, besleme, dizilim | `Refresh` |
| Başarılı iksir kullanımı (7 yol) | `OnPotion` |
| `main.cpp` heartbeat | Her 250 ms'de `Pulse`. Yalnız mühürü olan oyuncular gezilir. |

**Güvenlik kuralları:**
- Paylaşılan `CSkillProto` asla değişmez; yalnız hesaplanmış tam sayılar değişir.
- Motor hasarı `m_guard` ile motora geri girmez; proc özyinelemesi yoktur.
- Hedefler her vuruştan önce VID ile yeniden çözülür (ölü, başka haritada ya da PC olan atlanır).
- Kalabalık kontrolü (yavaşlatma, sersemletme) boss ve metin taşlarına uygulanmaz ve bağışıklık bayraklarına uyar. Çekme hiçbir ekolde yoktur.

## Ölçekleme

- Değerler roll'suz ve deterministiktir (K14). Her değer +0'daki `lo`'dan +5'teki `hi`'ye beslemeyle doğrusal ilerler (`Lerp`).
- Taban hasar: fiziksel ekollerde (0–9) `POINT_ATT_GRADE`, büyü ekollerinde (10–15) `POINT_MAGIC_ATT_GRADE`.
- Katalogda "becerinin vuruşunun %X'i" diye tanımlı etkiler (Tempo dalgası, çatlak, gölge ve Kıskaç, tepkime, kopya, Kor patlaması, aşırı yük) tetik becerinin tipik vuruşundan ölçeklenir: `SkillBase = taban × SkillScale` (`emblem_rules.h`, 2,0–4,0 kat).

### Destekler

Bir destek, kendi ekolünün alt sınıf becerilerine etki eder.

| Rol | +0 → +5 | Tavan |
|---|---|---|
| Odak | Ekol hasarı +%8 → +%15 | — |
| Akış | SP −%15 → −%30 | Toplam %50 |
| İvme | Bekleme süresi −%10 → −%20 | Toplam %40, taban 1 sn |
| Ufuk | Yarıçap +%10 → +%20; hedef +1 (+3'ten itibaren +2) | — |
| Siper | Alınan hasar −%4 → −%8 | Tüm Siperler toplamı %10 |

### Rezonans (K7)

- 3 parça: ana kaynak sınırı +1.
- 6 parça: ustalık. 3'lünün üst sürümüdür; ikisi üst üste binmez.
- Ejderha Nefesi'nde yanık tavanı her zaman 5'tir.

## 16 çekirdek

| # | Ekol | Tetik | Davranış | 6'lı ustalık |
|---|---|---|---|---|
| 0 | Kızıl Tempo | Üç Yönlü (1) | Cast'ten sonra 300/650/1000 ms'de 250 ms'lik pencere açılır. Pencerede aynı tuşa basmak (CG Input, sunucu saati) +%15–22 vurur ve 1 Tempo verir (max 5). 5 Tempo'da sıradaki cast'in 3. dalgası 2 hedefe iner. | 3/3 pencere: 4. dalga %60 |
| 1 | Rüzgâr Çemberi | Kılıç Çevirme (2) | 600 birim giden halka %70–90, dönüş %50–70 (max 8 hedef). Dönüş yolunda durmak halkayı **yakalar**: bekleme süresinin %40'ı iade edilir. Çekme ve toggle yoktur. | Yakalanan halka ters yöne bir kez daha fırlar |
| 2 | Fay Hattı | Güçlü Vuruş (18) / Şiddetli Vuruş (17) | 18, baktığın yöne 700 birimlik çatlak çizer (4 sn, en fazla 2). 17 çatlağa değerse her 100 birimde %40–55 dalga patlar; hedef başı en fazla 2 vuruş. | İki çatlak kesişirse kesişimde %150 patlama |
| 3 | Demir Nöbet | Güçlü Beden (19) / Kılıç Darbesi (20) | 19 aktifken gerçek PvE vuruşları yük verir (max 10). 20, ön koniye yük × DEF × %80–120 dalga gönderir. | 10 yükte 1 sn sersemletme |
| 4 | Gölge Eş | Suikast (31) / Hızlı Saldırı (32) | 31 bulunduğun yere 6 sn'lik gölge bırakır. 32'de gölge de %50 vurur. Gölgeyle hedef arasındaki açı ≥120° ise **Kıskaç**: +%25–35 ve 1 sn yavaşlatma. | İkinci gölge; üç yönlü Kıskaç +%15 |
| 5 | Toksin Simyası | Bıçak Çevirme (33) / Zehirli Bulut (35) | 33 sırayla Kükürt, Tuz, Cıva sürer. 35 tepkimeyi tetikler: K+T yavaşlatma; T+C savunma −%10–15 (6 sn); K+C %120–160 patlama; üçü birden hepsini yarı güçte uygular. | Tepkime 300 birimdeki 3 hedefe kopyalanır |
| 6 | Avcı Gözü | Tekrarlanan Atış (46) | Savaşta hareketsiz geçen her 0,5 sn 1 Odak verir (max 6). Hareket edince yarısı gider. 46 Odak başına %40'lık ek ok atar; arkadaki 1 hedefe %50 deler. | 6 Odak'ta toplamın %40'ı yankılanır |
| 7 | Tuzakçı | Ok Yağmuru (47) / Zehirli Ok (50) | 47, 1–3 tuzak kurar (6 sn, max 6). Yaklaşınca %45–65 vurur ve 2 sn yavaşlatır. 50 bütün tuzakları patlatır. | Patlayan tuzak bir kez küçük tuzak bırakır |
| 8 | Hayalet Kılıç | Parmak Darbesi (61) | 0,8 sn sonra kopya %40–60 ile tekrar vurur. Büyülü Keskinlik açıkken 2 kopya gelir. | Ejderha Dönüşü (62) de %30 ile tekrarlanır |
| 9 | Borç Mührü | Büyü Çözme (66) | 8 hedefe 6 sn'lik mühür basar. Mühürlüye verilen hasar kaydedilir; süre bitince kaydın %12–18'i geri ödenir. Hedef ölürse mühür bir kez en yakın hedefe geçer. | Geri ödeme 3 mühürsüz hedefe yeni mühür basar |
| 10 | Kor Halkası | Ateş Vuruşu (77) / Karanlık Küre (81) | 77, 400 birimlik halka bırakır (5 sn, 0,5 sn'de bir %10–15, en fazla 2 halka). 81 halkayı tüketir: kalan süreyle orantılı %150–220 (taban %75). | Yarı boyutta yeni halka (1 kez) |
| 11 | Ruh Kafesi | Ateş Hayaleti (78) | 1–3 ruh çağrılır (10 sn). Her biri saniyede en yakın hedefe %20–30 vurur. Karanlık Koruma açıkken 5 vuruş = 3 sn güçlenme (×2). | +1 ruh; güçlenmiş vuruş 1 hedefe sıçrar |
| 12 | Ejderha Nefesi | Ejderha Atışı (92) / Kükreme (93) | 92 Kor yığını basar (max 5). 93, 60° konide yığın başına %25–35 patlatır (Ufuk koniyi genişletir). | Konide olmayan yığınlar 3 hedefe yayılır |
| 13 | Muska Ağı | Uçan Tılsım (91) | 6 sn'lik muska (max 6). Birbirine 400 birim yakın 3 muska üçgen alan kurar; içindekilere 0,5 sn'de bir %40–50 vurur. | 4 muskayla kare alan, ×1,5 |
| 14 | Fırtına Yükü | Şimşek Pençesi (108) / Çağırma (107) | 108'in her isabeti 1 yük verir (max 4). 107, 3+ yüklü hedefleri patlatır: %80–120 ve 1 sn sersemletme. Felç alanı yoktur. | Patlama sıradaki yüklü hedefi tetikler (max 3) |
| 15 | Yaşam Akımı | İyileştirme/Çabukluk (109/110) / Şimşek Atma (106) | Parti üyesine 10 sn bağ kurar (max 4). Bağlıların PvE hasarının %3–5'i yük olur (tavan 50 × taban). 106 yükü hasar olarak boşaltır; HUD'daki **Kalkan** moduyla en yaralı bağlıya kalkan olarak verir (6 sn, max HP'nin yarısı). | Bağlı başına +%3 yük; kalkan herkese |

## Yeminler (K9)

Koşullar sunucuda izlenir; istemci hiçbir koşul bildirmez. Kefaret: lütuf 5 sn düşer (Tek Nefes'te 60 sn).

| Yemin | Durum |
|---|---|
| Ahenk, Ölçü, Yol, Sabır, Tek Nefes, Kusursuz, Kardeşlik, Siper Bağı | Uygulandı |
| Saat | Uygulandı: süre sınırlı bir zindan aşaması (K17 `d.set_goal` limiti) zamanında bitirilirse, 1,5 sn sonra başlayan aşamanın ilk 20 sn'sinde hasar +%5 → +%8. |
| Öncü | Uygulandı: boss'a en yakın parti üyesi olma koşulu ve alınan hasar azalması. Eksik: "boss seni hedeflerse partiye +%3" kısmı. |
| Sezgi | Uygulandı (K28): boss'la savaşırken 5 sn boyunca boss'tan hasar almamak bir yığın verir (en fazla 3, 8 sn). Boss telegraph sistemi eklenince koşul, telegraph'tan kaçmaya genişletilir. |

Kusursuz'un kritik hasar lütfu, kritik bayrağı `Damage`'a ulaşmadığı için kendi kritik şansı üzerinden **beklenen değer** olarak uygulanır.

## Denge simülasyonu (`tools/emblem_sim.py`)

- Simülatör değerleri `emblem_rules.h`'den okur (`CoreDamage`, `BaseCap`, `SkillScale`, `HunterArrowBps`); iki taraf birbirinden kopamaz.
- 60 sn'lik motor katkısını 9 PvE içerik türünde tahmin eder. Varsayımlar dosyadaki `ASSUMPTIONS` tablosundadır.
- Bu bir sıralama aracıdır, söz değildir. Kesin değerler canlı telemetriyle (plan §10) düzeltilir.

Katalogdaki başlangıç değerlerinden ayarlananlar:

| Ekol | Değer | Önce | Sonra |
|---|---|---|---|
| Tuzakçı | Tuzak vuruşu | %70–100 | %45–65 |
| Borç Mührü | Geri ödeme | %20–30 | %12–18 |
| Kor Halkası | Halka tiki | %20–30 | %10–15 |
| Ruh Kafesi | Ruh vuruşu | %35–50 | %20–30 |
| Muska Ağı | Alan tiki | %25–35 | %40–50 |
| Avcı Gözü | Ek ok | (yok) | %40 |

K13 ekollerinin (0–5) yüzdeleri değişmedi; yalnız beceri tabanına uygulanıyor.

Tam yapı (+5 besleme, 6 parça), `python tools/emblem_sim.py --markdown`:

| Ekol | boss | boss_mobile | metin | pack | wide | burst | moving | tank | party_boss | İlk 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 Kızıl Tempo | 37,915 | 37,915 | 19,906 | 39,813 | 39,813 | 4,247 | 39,813 | 39,813 | 37,915 | boss_mobile |
| 1 Rüzgâr Çemberi | 24,438 | 34,212 | 34,213 | 88,627 | 185,725 | 8,341 | 114,693 | 58,650 | 24,438 | wide, moving |
| 2 Fay Hattı | 27,573 | 21,703 | 42,649 | 89,657 | 153,431 | 20,797 | 70,089 | 73,113 | 27,573 | burst |
| 3 Demir Nöbet | 29,808 | 29,808 | 36,515 | 83,462 | 156,492 | 8,346 | 83,462 | 139,594 | 29,808 | tank |
| 4 Gölge Eş | 40,155 | 28,108 | 22,085 | 39,753 | 35,336 | 4,711 | 28,711 | 44,170 | 40,155 | boss, party_boss |
| 5 Toksin Simyası | 14,490 | 14,490 | 41,840 | 95,634 | 179,314 | 20,402 | 95,634 | 71,725 | 14,490 | wide, burst |
| 6 Avcı Gözü | 42,262 | 16,905 | 24,905 | 41,357 | 32,904 | 5,313 | 20,226 | 49,809 | 42,262 | boss, party_boss |
| 7 Tuzakçı | 31,535 | 23,967 | 48,564 | 102,123 | 174,831 | 11,840 | 79,923 | 83,253 | 31,535 | metin, pack |
| 8 Hayalet Kılıç | 38,812 | 38,812 | 34,931 | 75,684 | 116,438 | 8,073 | 75,684 | 64,041 | 38,812 | boss, boss_mobile |
| 9 Borç Mührü | 20,250 | 20,250 | 46,069 | 105,300 | 144,788 | 11,232 | 105,300 | 78,975 | 20,250 | pack, moving |
| 10 Kor Halkası | 27,923 | 27,923 | 48,866 | 100,524 | 167,541 | 11,914 | 72,601 | 83,770 | 27,923 | metin, tank |
| 11 Ruh Kafesi | 37,674 | 37,674 | 24,488 | 48,976 | 48,976 | 4,898 | 48,976 | 66,976 | 37,674 | boss_mobile |
| 12 Ejderha Nefesi | 18,112 | 18,112 | 41,206 | 94,185 | 176,597 | 20,093 | 94,185 | 70,639 | 18,112 | burst |
| 13 Muska Ağı | 0 | 0 | 44,376 | 101,430 | 190,181 | 10,143 | 101,430 | 76,072 | 0 | pack, wide, moving |
| 14 Fırtına Yükü | 20,700 | 20,700 | 46,575 | 93,150 | 93,150 | 19,872 | 93,150 | 93,150 | 20,700 | metin, tank |
| 15 Yaşam Akımı | 7,200 | 7,200 | 3,600 | 7,200 | 7,200 | 720 | 7,200 | 10,800 | 66,708 | party_boss |

Her ekol en az bir senaryoda ilk 3'te.


- Bu kabul kriteri **tam yapıda** sağlanıyor; CI'da `--check` ile doğrulanır.
- Düşük besleme ve parça sayısında bazı ekoller (Rüzgâr, Tuzakçı, Kor, Ruh, Fırtına) hiçbir senaryoda ilk 3'e girmiyor. Bu, yatırımın ödüllendirilmesinin beklenen sonucu. Canlı veriyle ayrıca izlenecek.

## Yoldaş Rol Mührü (K11)

Tek yuva vardır. Rol, ancak **çağrılmış bir pet** varken etkindir. Stat veya EXP çarpanı vermez.

| Rol | Etki (+0 → +5) |
|---|---|
| Toplayıcı | K18 temel ganimet menzili 30 m'den 40 → 50 m'ye çıkar. |
| Muhafız | Her 10 sn'de sahibine max HP'nin %2 → %4'ü kadar kalkan verir. Motorun kalkan havuzuyla ortaktır; tavanı max HP'nin yarısıdır. |
| Avcı | Sahibi savaşırken, 15 m içindeki seçili PvE hedefine her 2 sn'de bir saldırı gücünün %15 → %25'i kadar vurur. |
| Kâşif | Her 30 sn'de yakındaki (~90 m) en yakın metin taşının ya da boss'un yönünü ve uzaklığını bildirir; hedefin üzerinde işaret efekti gösterir (harita sırları). |

## Henüz bu PR'da olmayanlar

- K19 sınıf ve ekol başına VFX profili: ilk geçişte mevcut vuruş efektleri kullanılıyor.
- Hasar sayılarının kısaltılması (K16).

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/emblem_engine` (MSVC): ölçek, rezonans, eşleme, destek tabanları, Siper tavanı, Tempo pencereleri, geometri, yeminler, paket boyutları | ✅ |
| MSVC game+db (`SEAL_VAULT` + `EMBLEM_V2` açık) | ✅ |

## Açık canlı testler

- [ ] Her ekolün çekirdeğini kuklada dene. Hasarın sunucu logu ile HUD tutarlı olmalı.
- [ ] Boss ve metin çekilmemeli. Sersemletme ve yavaşlatma boss'a işlememeli.
- [ ] Tempo: pencere dışı basış hiçbir şey yapmamalı; pencere başına bir basış sayılmalı.
- [ ] Rüzgâr: halkayı yakalayınca beceri erken kullanılabilmeli.
- [ ] Ölüm, warp, logout ve kanal değişiminde alan, işaret ve yük kalmamalı.
- [ ] Yemin bozulması ve yeniden tutulması: Ahenk'te aynı beceri, Tek Nefes'te iksir (60 sn), Kusursuz'da hasar alma.
- [ ] Parti: Kardeşlik kritik paylaşımı, Siper Bağı aktarımı, Yaşam Akımı bağ, yük ve kalkan; partiden çıkış ve uzaklaşma.
- [ ] Flag kapalıyken Arts eskisi gibi çalışmalı.
