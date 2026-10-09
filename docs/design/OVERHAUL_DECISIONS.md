# Büyük Revizyon — karara bağlanan mimari

Kaynak: [Claude görevi #19](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/19), 2026-10-08. Aşağıdaki K1–K8 kararları revizyon planındaki açık notların ve eski rezervasyonların yerini alır.

### K1 — Migration numaralandırma
- Eski 006–011 rezervasyonları **iptal**. Rezervasyon yok: yeni migration **PR açılırken sıradaki boş numarayı** alır (şu an 007).
- İki açık PR aynı numarayı alırsa, **ikinci merge edilecek olan** rebase edip numarasını kaydırır. Main'e girmiş migration asla değiştirilmez/yeniden numaralanmaz.
- **Canlıdan önce DB sıfırlanacak (kullanıcı kararı).** Lansman öncesi son pakette tüm migration zinciri tek `000_launch_baseline.sql` şemasında birleştirilir; canlı sonrası migration'lar baseline'dan devam eder. Dev/test DB'leri her zaman sıfırlanabilir.
- Revizyon sırasıyla beklenen ilk numaralar (bilgi amaçlı, bağlayıcı değil): Envanter → 007, Mühür Kasası → 008, Yazıtlar → 009.

### K2 — Tarihsel çift biyolog bonusu
Uzlaştırma yapılmaz: canlı öncesi DB sıfırlanır. Test sunucularında gerekirse DB sıfırlanır.

### K3 — Mühür HUD/VFX taşıma
`art_hud`/`art_vfx` chat-command kanalı yeni sistemde kullanılmaz. Tipli paket:
```
GC::EMBLEM_STATE (header, length, uint8 resourceType, uint8 stacks, uint8 maxStacks,
                  uint8 charges, uint8 maxCharges, uint16 flags, uint32 remainingMs, uint32 totalMs)
GC::EMBLEM_VFX   (header, length, uint32 vid, uint16 effectId, int32 x, int32 y, uint16 radius)
```
Sunucu/istemci `static_assert` boyut eşleşmesi zorunlu; header'lar `packet_headers.h` + client `Packet.h` aynı PR'da. Eski Arts chat kanalı Mühür motoru PR'ında kaldırılır.

### K4 — Zanaat Rotası kapsam atfı
Plandaki "§4.4" atfı hatalı. Zanaat Rotası kapsamı: Plan §1 satır 5 (Crafting Bench cevabı) + uygulama sırası 7 + §8 QoL. Kurallar: **eşya bozulması (brick) yok**; her eşyanın zanaat bütçesi var, her işlem bütçeden düşer, sonuç aralığı işlemden önce gösterilir; tek satır inceltme; craft + yang + malzeme tüketimi tek atomik işlem.

### K5 — Aura roll aralıkları (başlangıç değerleri; emblem_sim ile ayarlanır)
Normal havuz (4 aura yuvası):
| Aura | Roll | Bedel/sınır |
|---|---|---|
| Usta Eli | Beceri hasarı +%5–30 | Beceri SP maliyeti +%25 (sabit) |
| Vahşi Kol | Ortalama hasar +%5–25 | Normal vuruş başına max HP %1 (HP %25 altında alınmaz) |
| Zihin Derinliği | Max HP +1.000–6.000, Max SP +1.000–6.000 | — |
| Ejder Lütfu | Kritik +%1–10, normal hasar direnci +%1–10 | — |
| Orman Lütfu | Saldırı Değeri +30–120, hareket hızı +10–40 | — |
| Çürüme | Zehir/lanet etkisindeki hedefin HP yenilemesi 3–6 sn durur | Boss'ta süre yarıya |
| Cesaret Pelerini | Pelerin menzili +50–300 birim | — |
| Akış Tasarrufu | Tüm beceri SP maliyeti −%5–20 | — |
| Sersemletici Darbe | Normal vuruşta %1–5 şansla 1–2 sn sersemletme | Bağışıklığa uyar, boss hariç, hedef başı 10 sn iç CD |

Mistik havuz (en fazla 2 mistik takılı):
| Aura | Roll | Bedel/sınır |
|---|---|---|
| SP Perdesi | Alınan hasarın %3–12'si önce SP'den düşer | SP %10 altında devre dışı |
| Tam Can | HP %95+ iken hasar +%3–12 | — |
| Kalkan Çekirdeği | Kalkan 5.000–25.000 + max HP %1–8 | Kalkan %15 fazla hasar alır; 5 sn hasarsız kalınca sn'de %3–6 dolar |
| Hayalet Yürüyüş | Normal mobların içinden geçme | Roll yok; boss/metin hariç |
| Demir Deri | Vuruş başına −300–2.000 düz azaltma | Azaltma vuruşun en fazla %50'si |
| İnfazcı | HP %10–25 altındaki hedefe +%8–20 | — |
| Kan Emici | Verilen hasarın %0,5–2'si HP | Vuruş başına max HP %2 tavan |
| Son Direniş | HP %10–25 altında alınan hasar −%8–20 | — |
| Yoğun Büyü | Beceri hasarı +%10–22 | Beceri SP maliyeti +%10–30 |
| Amansız | Aynı hedefe ardışık normal vuruş başına +%2–4 | 3–6 yığın, hedef değişince sıfırlanır |
| Vahşi Yük | Normal vuruş hasarı +%8–18 | — |
| Kıyım | Mob öldürünce 4–6 sn PvE hasar +%4–8 | Yenilenir, yığılmaz |
| Yük Hayvanı | Öldürmede max HP/SP'nin %1–4'ü | — |
| Sürü Kırıcı | 3+ yakın mob varken hasar +%8–16 | — |
| Direnç Kırıcı | Seçili 1 direnç tipinin %1–5'ini yok say | 12 tip; tip drop'ta belirlenir |

### K6 — Ustalık yazıtı
Roll yok: alt sınıfın tüm becerilerine +2 seviye; etkin seviye tavanı 50 (diğer seviye bonuslarıyla birlikte tek kez hesaplanır, aşamaz). Kaynak: Kahraman zindanı.

### K7 — 16 ekolün 6'lı rezonans ustalıkları (3'lü = ana kaynak sınırı +1)
Başlangıç değerleri; `tools/emblem_sim.py` ile ayarlanır. Hepsinde hedef sınırı, boss/metin çekilmez, sersemletme bağışıklığına uyulur.
| Ekol | 6'lı ustalık |
|---|---|
| 0 Kızıl Tempo | 5 Tempo harcamasında 4. dalga (%60) |
| 1 Rüzgâr Çemberi | Isı 100'de kapanmak yerine Fırtına Patlaması (%150, 8 hedef), ısı sıfırlanır; 20 sn iç CD |
| 2 Sismik Yankı | Son artçı 2 sn çatlak bırakır; içindekiler +%10 hasar alır |
| 3 Diken Nöbeti | 10 yükle boşaltılan dalga 1 sn sersemletir |
| 4 Gölge İzi | İz zinciri 3 → 5; her geçişte 1 sn görünmezlik |
| 5 Toksin Simyası | Patlamada yayılan yığın %50 → %100 |
| 6 Avcı Gözü | 6 Odak'lı atış %40 ile bir kez yankılanır |
| 7 Tuzakçı | Patlayan tuzak bir kez küçük tuzak bırakır |
| 8 Hayalet Kılıç | Kopyalar Ejderha Dönüşü'nü de %30 ile tekrarlar |
| 9 Borç Mührü | Geri ödeme patlaması en fazla 3 mühürsüz hedefe yeni mühür basar |
| 10 Kor Halkası | Halka patlayınca yarı boyutta yeni halka bırakır (1 kez) |
| 11 Ruh Kafesi | Ruh sayısı +1; güçlenmiş ruh vuruşları 1 hedefe sıçrar |
| 12 Ejderha Nefesi | Koni sonunda tüketilmeyen Kor yığınları yakın 3 hedefe yayılır |
| 13 Muska Ağı | 4 muska kare alan kurar; alan hasarı ×1,5 |
| 14 Fırtına Yükü | Aşırı yük patlaması sıradaki yüklü hedefi tetikler (en fazla 3 zincir) |
| 15 Yaşam Akımı | Bağlı müttefik başına +%3 yük; kalkan seçilince tüm bağlılara uygulanır |

### K8 — Plan hipotezleri
Rakip performans/denge yorumları hipotezdir; kabul kanıtı yalnız kendi ölçümlerimizdir (Codex notu kabul edildi). Kaynak satır numaraları ipucudur; güncel sembol doğrulanır (kabul edildi). xmas/lover/GuildWar çağıranları kaldırılmadan handler silinmez (kabul edildi, Temizlik-2'ye bağlı).


## Veri kaynağı ve uygulama sınırı

- K5–K7 sayısal tasarım kaynağı: [catalog-v2.json](emblem/catalog-v2.json). 24 aura (9 normal, 15 mistik), sabit Ustalık Yazıtı ve 16 ekolün rezonans ustalığı.
- Katalog yalnız tasarım verisidir (`design_only`, `runtime_enabled: false`); motor, paket veya item vnum üretmez. PR #10 içindeki `catalog-v1.json` 24 sınıf mührü temelidir; bu bağımsız v2 karar verisi o açık PR'ı kopyalamaz/değiştirmez. Motor fazında aynı kaynak akışına birleştirilip doğrulanacaktır.
- Yüzdeler tam sayı basis point (100 = %1), süreler milisaniye; ham karar metni her kayıtta korunur. İsimler prototip anahtarıdır, paket/item kimliği değildir. Sayılar başlangıç dengesidir, simülasyon sonucu sayılmaz.
- K1'deki eski aralık ifadesi tüm uygulanmamış rezervasyonları (007–012 dahil) iptal eder. Main'deki 001–006 korunur. 000 launch baseline yalnız gelecekteki lansman tesliminde dev zincirini ayrı bir kurulum yolu olarak birleştirir; mevcut migration runner'ına bugün eklenmez.
- Bu veri/doküman teslimi DB sıfırlamaz, launch baseline üretmez, paket header ayırmaz veya oyun mekaniklerini etkinleştirmez. Paketlerde header/length genişliği ve packing, motor PR'ında iki uçta aynı sözleşme ve static_assert ile kesinleştirilir.
