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

### K5 — İptal: aura roll kataloğu
Issue #21 K9 kararı bu listeyi iptal eder. 24 aura ve Normal/Mistik havuzları
uygulanmayacak; yerine sabit değerli, davranış koşullu Yemin Mühürleri gelir.
Eski §3.10 ruh/yoldaş stat ve EXP çarpanları da iptal: K10 Hatıralar ve K11 rol yetenekleri.
Eski içerik Git geçmişinde korunur; aktif veri kaynağı değildir.

### K6 — Ustalık yazıtı
Roll yok: alt sınıfın tüm becerilerine +2 seviye; etkin seviye tavanı 50 (diğer seviye bonuslarıyla birlikte tek kez hesaplanır, aşamaz). Kaynak: Kahraman zindanı.

### K7 — 16 ekolün 6'lı rezonans ustalıkları (3'lü = ana kaynak sınırı +1)
Başlangıç değerleri; `tools/emblem_sim.py` ile ayarlanır. Hepsinde hedef sınırı, boss/metin çekilmez, sersemletme bağışıklığına uyulur.
| Ekol | 6'lı ustalık |
|---|---|
| 0 Kızıl Tempo | Kusursuz üçlü zamanlamada (3/3) 4. dalga (%60) |
| 1 Rüzgâr Çemberi | Yakalanan halka bir kez ters açıyla yeniden fırlar |
| 2 Fay Hattı | İki çatlak kesişince kesişimde %150 patlama |
| 3 Demir Nöbet | 10 yükle boşaltılan dalga 1 sn sersemletir |
| 4 Gölge Eş | İkinci gölge; üç yönlü Kıskaç +%15 ek hasar |
| 5 Toksin Simyası | Tepkime 300 birim içindeki en fazla 3 hedefe aynı reaktifleri kopyalar |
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

- #21 K9–K19, çelişen #19/#20 kararlarının yerini alır. K1–K4, K6 ve K8 korunur;
  K5 iptal, K7'nin 0–5 kayıtları K13'e göre güncellendi.
- `emblem/catalog-v2.json` dosya adı korunur, schema_version **3** olur.
  Yeminler, Hatıra/rol/damga sözleşmeleri ve 16 ekol tasarım verisidir;
  `design_only`, `runtime_enabled: false`. K19 tablo taslağı `vfx_profile.txt` içindedir.
- Yüzdeler basis point (100 = %1), süreler ms. +0/+5 Yemin değerleri sabittir;
  issue'da verilmeyen ara seviyeler ve sayısal bütçeler motor/simülasyon review'ında kesinleştirilir.
- V1 prototip kimlikleri korunur; metadata ve kopya CRC yeniden üretilir.
  Bu teslim DB sıfırlamaz, migration, yeni paket veya canlı efekt oluşturmaz.

## 12 Ekim 2026 — K9–K19 farklılaşma revizyonu

Kaynak: [Issue #21](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/21), bütün yorumlarıyla;
[son K19](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/21#issuecomment-6123126106)
önceki üç katmanlı K19'un yerini alır. Karşılaştırma: [Nihor site analizi](NIHOR_SITE_ANALYSIS.md).

### K9 —Yemin Mühürleri (aura yuvalarının yerine)
İlke: Nihor'un auraları "stat çubuğu + bedel". Bizim yuvalar **davranışı ödüllendirir**. Her yeminin üç parçası var:
- **Koşul:** oyuncunun yerine getirdiği davranış.
- **Lütuf:** koşul tutulduğu sürece aktif olan etki.
- **Kefaret:** koşul bozulunca lütuf 5 sn düşer; başka ceza yok.

Yuva ve görüntü kuralları:
- 3 yuva. **Ağır Yemin** en fazla 1 tane; daha güçlü, daha zor koşullu.
- Roll satırı **yok**: sabit değer ve +0→+5 besleme. RNG yok.
- Yemin durumu (tutuluyor / bozuldu) HUD'da `GC::EMBLEM_STATE` paketiyle gösterilir.

| # | Yemin | Koşul | Lütuf (+0 → +5) |
|---|---|---|---|
| 1 | Ahenk | Aynı beceriyi art arda kullanma | Her farklı beceri 1 Ahenk (max 4); yığın başı beceri hasarı +%2 → +%3 |
| 2 | Ölçü | SP'yi %40–70 aralığında tut | Beceri CD'leri −%6 → −%10 |
| 3 | Yol | Savaşta hareket et | Her 300 birim 1 Adım (max 3); sıradaki beceri yarıçapı Adım başı +%6 → +%9 |
| 4 | Sezgi | Boss telegraph'ından hasarsız çık | 8 sn boyunca boss hasarı +%4 → +%7; 3 kez yığılır |
| 5 | Kardeşlik | 800 birim içinde en az 1 parti üyesi olsun | Kritik şansının %10 → %15'ini en yakın üyeye paylaştırır (alan kaybetmez) |
| 6 | Siper Bağı | Partide ol | En düşük HP'li üyenin aldığı hasarın %10'unu sen alırsın; aldığın her %5 max HP için 6 sn savunma +%3 → +%5 (tavan %15) |
| 7 | Saat | Zindan aşamasını hedef sürenin altında bitir | Sonraki aşamanın ilk 20 sn'si boyunca hasar +%5 → +%8 |
| 8 | Sabır | 3 sn hiç beceri kullanma, sadece normal vuruş yap | Sıradaki becerinin hasarı +%15 → +%25 (CD: 3 sn) |
| A1 | **Ağır: Tek Nefes** | Hiç iksir kullanma (60 sn pencere) | Tüm hasar +%8 → +%12; iksir kullanılırsa 60 sn kefaret |
| A2 | **Ağır: Öncü** | Partinin en önünde ol (boss'a en yakın oyuncu sen ol) | Aldığın hasar −%8 → −%12; boss'un hedefi sen olursan partiye +%3 hasar |
| A3 | **Ağır: Kusursuz** | 30 sn boyunca hiç hasar alma | Kritik hasar +%15 → +%25; ilk vuruşu alınca sıfırlanır |

Teknik notlar:
- Koşul sayaçları sunucuda tutulur; istemci hiçbir koşulu bildirmez.
- Telegraph kaçınma (#4), GFX-04 telegraph olay ID'siyle sunucu hasar kaydından hesaplanır.
- Parti yeminlerinde (#5, #6) mesafe ve parti üyeliği her pulse'ta yeniden doğrulanır.
- PvP etkisi yoktur.

### K10 — Hatıra Yuvaları (Ruh mühürlerinin yerine)
- Koleksiyon temellidir, sandık kumarı yoktur. Her boss'u **ilk kez** kesmek hesap genelinde bir **Hatıra** açar.
- 4 yuva. Her Hatıra, o boss'un temasına bağlı tek bir pasif verir. Örnek: buz temalı boss → yavaşlatma direnci ve buz direnci.
- Hatıralar Zorluk kademesiyle (Normal, Usta, Efsane) üç aşamada güçlenir: aynı boss'u üst kademede kesmek Hatıra'yı yükseltir.
- Ticareti yapılamaz; hesap geneli koleksiyon panelinde gösterilir. Uzun vadeli hedef olarak tüm içeriği gezdirir.

### K11 — Yoldaş Rol Mührü (Yoldaş mührünün yerine)
- Tek yuvadır ve pet'in **aktif rol yeteneğini** belirler.
- Roller:
  - **Toplayıcı:** loot toplama menzili ve kategori filtresi.
  - **Kâşif:** keşif seferi slotu ve harita sırlarını gösterme.
  - **Muhafız:** 10 sn'de bir sahibine küçük bir kalkan.
  - **Avcı:** işaretlenen hedefe saldırır.
- Pet stat çarpanı ve EXP çarpanı **yoktur**.

### K12 — "Göksel Yazıtlar" → **Hüner Damgaları**
- Rastgele pasif basma **yoktur**. Her saldırı becerisinin kendi küçük **Hüner Ağacı** vardır: 3 kademe, her kademede 2 seçenekten biri seçilir.
- Seçim deterministiktir. Mevcut 4 aile (Güç, Ritim, Alan, Odak) seçenek havuzu olarak korunur.
- Kademeler Yıldız Haritası'ndaki mitik düğümlerle açılır (eski plan).
- Yeniden seçim ücretlidir (yang + Hüner Mürekkebi) ama **sıfır RNG**.
- Ustalık (K6) değişmez: +2 seviye, tavan 50.
- `player_skill_rune` tablosu `player_skill_mark` olarak adlandırılır. Migration henüz yazılmadığı için kayıp yok.

### K13 — Ekol yeniden tasarımları (çekirdek + 6'lı ustalık)
Destek rolleri (Odak, Akış, Ufuk, İvme, Siper) ve hedef sınırı kuralları aynen geçerli. Katalog id'leri değişmez. Sadece Ekol 3'ün adı değişir: "Diken Nöbeti" → **Demir Nöbet**.

- **0 Kızıl Tempo — ritim zamanlaması:**
  - Üç Yönlü Kesme'nin dalgaları arasında HUD'da kısa bir "kızıl an" penceresi (250 ms) belirir. Pencerede tuşa tekrar basmak dalgayı +%15–22 güçlendirir ve 1 Tempo verir (max 5).
  - 5 Tempo'da sıradaki Üç Yönlü'nün 3. dalgası iki hedefe birden iner.
  - Pencere sunucuda doğrulanır: istemci zamanı değil, sunucu tick'i esas alınır.
  - 6'lı: kusursuz üçlü zamanlamada (3/3) 4. dalga gelir (%60).
- **1 Rüzgâr Çemberi — bumerang:**
  - Kılıç Çevirme, 600 birim ileri giden ve geri dönen bir rüzgâr halkası fırlatır: gidişte %70–90, dönüşte %50–70 hasar, en fazla 8 hedef.
  - Halka dönüşte oyuncuya **yakalanırsa** CD'nin %40'ı iade edilir. Yakalama, halkanın dönüş yolunda durmak demektir.
  - Toggle ve çekme yoktur.
  - 6'lı: yakalanan halka bir kez daha, ters açıyla fırlar.
- **2 Sismik Yankı → Fay Hattı (doğrusal):**
  - Güçlü Vuruş, baktığın yönde 700 birimlik bir çatlak çizgisi bırakır (4 sn).
  - Şiddetli Vuruş çizgiye değerse çatlak uçtan uca **dalga** hâlinde patlar: her 100 birimde bir vuruş, %40–55, hedef başı en fazla 2 vuruş.
  - Tekrar ve rastgele konum yoktur.
  - 6'lı: iki çatlak kesişirse kesişim noktasında %150 bir patlama.
- **3 Demir Nöbet (eski Diken Nöbeti):** mekanik aynı (yükü biriktir, Kılıç Darbesi ile boşalt). "Diken", "thorn" ve "yansıtma" terimleri kullanılmaz. 6'lı ustalık (#20) korunur.
- **4 Gölge İzi → Gölge Eş:**
  - Suikast, bulunduğun yerde 6 sn'lik bir gölge eş bırakır. Hızlı Saldırı'yı hem sen hem gölge aynı hedefe yaparsın.
  - Hedefe iki zıt yönden (≥120° açı) vurulursa **Kıskaç**: +%25–35 hasar ve 1 sn yavaşlatma (bağışıklığa uyar).
  - Işınlanma ve zincir yoktur.
  - 6'lı: ikinci gölge eş; üç yönlü Kıskaç +%15 ek hasar verir.
- **5 Toksin Simyası → reaktif simya:**
  - Bıçak Çevirme, hedefe sırayla 3 reaktiften birini sürer: Kükürt, Tuz ve Cıva (sıra HUD'da görünür).
  - Zehirli Bulut hedefteki reaktif kombinasyonuna göre tepkime üretir:
    - K+T: yavaşlatan sis.
    - T+C: savunma eritme (−%10–15, 6 sn).
    - K+C: tek seferlik %120–160 patlama.
    - K+T+C: üçü birden, yarı güçte.
  - Ölümde zincirleme patlama yoktur.
  - 6'lı: tepkime, 300 birim içindeki 3 hedefe aynı reaktifleri kopyalar.

### K14 — Eşya ilerlemesi: tek eksen, sıfır gerileme
Nihor'da paralel +%1/rank eksenleri birikiyor: item rank 1–11, kalite, cevher yuvası, yuva rankı, kuşak taşı, booster rankı ve diğerleri. Üstüne yükseltmede düşme ve kırılma var; Chaos ile değer düşüşü ve Divine ile değer kaybı da var. M2DEV:
- **Tek ilerleme ekseni — Isıl İşlem (0–10):** Her eşyada tek ekseni. Her kademe temel statları ve efsunları birlikte büyütür. Malzeme kategoriye göre değişir; sistem tek.
- **Gerileme ve kırılma yok:** +9 yükseltmede başarısızlık eşyayı düşürmez ve kırmaz; **İlerleme Puanı** verir (pity). Puan dolunca bir sonraki deneme garanti olur. Kutsama kâğıdı ve büyülü taş türü koruma item'ları gereksizleşir.
- **Efsun inceltme:** Zanaat Rotası (K4) bütçesi içinde tek satır, sonuç aralığı önden gösterilir. Hiçbir işlem mevcut değeri **düşüremez**: yeni değer eskisinden kötüyse eskisi korunur ve bütçe yine harcanır.
- **Kademe (tier) sistemi:** T1–T7 yeterli. T6–T7 sadece Efsane zorluk kaynaklarından gelir.

### K15 — Kapı yok, eşik var
Nihor'da P450 seti olmadan bazı haritalarda **hiç hasar verilemiyor** ("God's Strike" kapısı). M2DEV:
- Hasar sıfırlayan kapı yoktur. Her bölgenin bir **Direnç Eşiği** vardır. Eşiğin altında hasar kademeli düşer (−%20 / −%40 / −%60), ama asla sıfır olmaz.
- Eşik ve oyuncunun eşiğe göre durumu harita seçiminde ve Keşif Haritası'nda açıkça gösterilir ("Bu bölge için 2 kademe eksiksin").
- Paragon kapıları sadece harita erişimi içindir; güç kapısı olarak kullanılmaz.

### K16 — Sayı ölçeği ve okunabilirlik
- Nihor hasarı milyar basamaklarında; ekranda okunmuyor. M2DEV, HP'yi int32 sınırında tutan Seçenek A'yı korur.
- Hasar sayıları kısaltılarak gösterilir (1,25 B / 3,4 Mn). Kritik ve ekol vuruşları renk ve ikonla ayrışır. Oyuncu "tam sayı" moduna geçebilir.
- Hasar ölçer ve seans özeti sayıları da aynı biçimi kullanır.

### K17 — Zindan tasarımı: kısa, hızlı, tekrar oynanır (kullanıcı kararı)
**Kullanıcı kararı (2026-10-12): Zindanlar kısa ve hızlı olacak, farm döngüsüne uygun.** Bu karar plan §5'teki "5–12 dk hedef / 1 dakikada bitmemeli" maddesini **iptal eder**.

**Süre hedefleri:** Uygun ekipmanla ölçülür ve `emblem_sim` ile test sunucusu loglarından doğrulanır.

| Zindan tipi | Hedef süre |
|---|---|
| Farm zindanı (Normal) | 1–3 dk |
| Usta kademesi | 3–5 dk |
| Efsane kademesi / haftalık zirve | 6–10 dk |

**Akış (QoL):**
- Anahtar, sütun ve kapı avı yok.
- Aşama hedefi HUD'da görünür: mob sayacı, metin sayacı ve süre.
- Hedef tamamlanınca **1,5 sn sonra otomatik geçiş** olur. Partide tek tıkla "bekle" seçeneği vardır; ayar menüsünden kapatılabilir.
- Boss odası hazır doğar; boss duvara sıkıştırılmadan açık alanda kesilir.
- Zindan sonu ödül sandığı tek ekranda gelir. **"Tekrar gir"** butonu vardır; bilet ve bekleme süresi sunucuda doğrulanır.

**Farkımız (hız korunurken):**
1. **Kısa boss mekaniği:** Her boss'ta tek bir telegraph vuruşu ya da 1 öncelikli hedef bulunur, birkaç saniye sürer. Akışı kesmez, Sezgi Yemini'ni (K9-4) besler. Boss'u eritmek serbesttir.
2. **Mutatör rotasyonu:** Haftalık zindan mutatörleri vardır (ör. "metinler patlar", "elit dalga"). Ödül çarpanı sadece materyal ve EXP içindir; zorunlu değildir.
3. **Hız sıralaması:** Kademe ve parti boyutu (1/2–3/4–5) bazında ayrı tutulur. Sıralama tek bir sınıfa kayarsa denge alarmı çalar (plan §5.4).
4. **Ekonomi koruması:** Zindanlar kısa olduğu için ödüller giriş başına değil **saatlik verim bütçesine** göre ayarlanır. Sınır bilet, bekleme süresi ve günlük tam ödül sayısıdır; sonrasında azalan getiri uygulanır. Ekonomi telemetrisi bu bütçeyi izler (plan §10).
5. **Saat Yemini (K9-7):** Süre hedefleri bu tabloya göre ayarlanır.

### K18 — Ganimet: pet eşyası değil, temel özellik
- Nihor'da otomatik toplama, crafting ile yapılan bir pet item'ı. M2DEV'de otomatik toplama **herkese açık temel özellik**tir.
- Mevcut `ENABLE_LOOT_FILTER` ile kategori ve nadirlik filtresi kullanılır.
- Malzemeler doğrudan Malzeme Deposu'na gider. Sohbette "Ganimet" sekmesinde özet akış görünür, ana sohbeti boğmaz.
- Toplayıcı rolü (K11) sadece menzili ve öncelik kuyruğunu iyileştirir.

### K19 güncellemesi — Kişiselleştirilmiş "çatapat": her sınıf, ekol ve damga için farklı efekt (kullanıcı kararı)

Bu yorum, bir önceki K19 yorumunu genişletir ve onun yerine geçer. İlke: patlama hissi her yerde var, ama **her build kendi patlamasına sahip**. Efekte bakan oyuncu sınıfı, ekolü ve seçilmiş damgayı anlayabilmeli.

### 1. Katmanlı VFX profili (veri güdümlü)
Her isabet efekti 4 katmanın birleşimidir. Katmanlar `vfx_profile.txt` tablosundan seçilir; kod sabit efekt adı içermez.

| Katman | Kim belirler | Örnek |
|---|---|---|
| **Temel** (çekirdek parlama + kıvılcım) | Alt sınıf (8) | Bedensel savaşçı: ağır kıvılcım, toz. Okçu: ince delici ışık çizgisi. Kara büyü: koyu duman ve kor. İyileştirme şamanı: mavi-beyaz statik çıtırtı |
| **İmza** (renk + parçacık şekli) | Ekol (16) | Kızıl Tempo: kızıl kesik çizgi. Rüzgâr Çemberi: yeşil-beyaz bumerang izi. Fay Hattı: çatlak ve kaya parçası. Demir Nöbet: çelik pul. Gölge Eş: mor siluet. Reaktif simya: sarı/beyaz/gümüş damla ve tepkime rengi. Avcı Gözü: odak mercek parlaması. Tuzakçı: zemin rün halkası. Hayalet Kılıç: yarı saydam kopya izi. Borç Mührü: altın mühür damgası. Kor Halkası: zeminde kor çember. Ruh Kafesi: yörüngede dönen ruh küreleri. Ejderha Nefesi: koni alev. Muska Ağı: muskalar arası ip ışığı. Fırtına Yükü: yük göstergeli kıvılcım. Yaşam Akımı: yeşil akım bağı |
| **Damga değiştiricisi** | Seçili Hüner Damgası (K12) | Aşağıdaki tablo |
| **Durum vurgusu** | Kritik, ekol zirvesi, aktif yemin | Kritikte halka dalga ve hit-stop. Zirve anında (kızıl an, fay patlaması, tepkime) büyük patlama. Yemin tutuluyorsa karakter ayağında ince bir yemin ışığı |

### 2. Hüner Damgası → efekt değişimi
Her damga seçimi, beceriyi görsel olarak da değiştirir. Oyuncu hangi damgayı seçtiğini efekten görür.

| Aile | Görsel değişim |
|---|---|
| Güç (hasar, kritik, boss) | Kıvılcım daha iri ve yoğun; vuruşta hafif kamera sarsıntısı |
| Ritim (CD, şarj, hız, SP) | Efekt hızlanır; karakter arkasında kısa bir hayalet izi (afterimage); çift şarjda çift parlama |
| Alan (yarıçap, menzil, hedef, ek vuruş) | Patlamaya zeminde genişleyen halka eklenir; ek vuruşta ikinci küçük patlama |
| Odak (ekol kaynağı) | Ekol imza rengi doygunlaşır; kaynak yığını efekt boyutuna yansır (ör. Tempo 5'te en büyük kızıl kesik) |

Aynı beceride 3 damga birleşebilir; katmanlar üst üste biner. Bütçe sınırı 5. maddededir.

### 3. Görünüm stilleri (kozmetik, güç vermez)
- Her ekol için 3 **efekt stili** vardır:
  - Varsayılan
  - Başarımla açılan
  - Sezon ödülü / mağaza
- Stil sadece rengi ve parçacık dokusunu değiştirir; şekil, boyut ve zamanlama aynıdır (okunabilirlik korunur).
- Stiller Görünüm Arşivi'nde (plan §1 satır 9) hesap genelinde toplanır. Önizleme mevcuttur.
- Mağaza güç satmaz kuralı geçerlidir: stil hiçbir stat değiştirmez.

### 4. Hit-stop, kamera ve sayılar
- **Hit-stop:** Kritikte ve zirve anında sadece kendi karakterin 40–60 ms duraksar. Sunucu zamanlaması etkilenmez.
- **Kamera:** Hafif sarsıntı. Ayardan kapatılabilir, şiddeti ayarlanabilir.
- **Hasar sayısı:**
  - Kısaltılmış biçim (K16).
  - Ekol rengi, kritikte "pop" animasyonu.
  - Aynı hedefe 100 ms içinde gelen sayılar birleşir.
  - Ayarlar: boyut, sadece kritik, gizle.

### 5. Bütçe ve okunabilirlik (kural)
- **Öncelik sırası:** boss telegraph (her zaman en üstte, kapatılamaz) > kendi efektlerin > parti > diğer oyuncular.
- **Diğer oyuncular:** Kalabalıkta efektleri otomatik olarak sadece Temel katmana iner. Ayar seçenekleri: Tam / Sade / Kapalı.
- **Parçacık tavanları:** Ekran başına toplam parçacık tavanı ve isabet başına en fazla 14 kıvılcım. Damga katmanları bu tavanı aşmaz.
- **Performans hedefi:** 1.000 oyunculu merkezde 60 FPS, önce/sonra FPS tablosuyla.

### 6. Uygulama
- Sadece istemci, `ENABLE_COMBAT_VFX` flag'i arkasında. Sunucu paketi değişmez:
  - İsabet ve kritik mevcut hasar paketinden okunur.
  - Ekol ve damga bilgisi oyuncunun kendi durumundan gelir.
  - Başka oyuncular için bu bilgi Mühür motorundaki `GC::EMBLEM_STATE` yayınına eklenir (motor PR'ında).
- **Asset:** Mevcut `.mse`/`.mde` efektleri, parçacıklar ve dokular yeniden renklendirilir ve zamanlanır. Rakip efekt dosyası kullanılmaz (GFX-05 kaynak tablosu).
- **Sıra:**
  1. İsabet patlaması, sayı birleştirme ve bütçe sistemi mühür motorundan önce yapılabilir.
  2. Ekol imzası ve damga katmanları Mühür motoru ve Hüner Damgaları paketleriyle birlikte yapılır.
- **Kabul ölçütleri:**
  - 8 alt sınıf × 2 ekol için yan yana karşılaştırma videosu ya da ekran görüntüsü.
  - Kalabalık ve boss sahnesinde okunabilirlik kontrolü.
  - Önce/sonra FPS tablosu.


### Uygulama açıklıkları ve kapsam sınırı
- K9 genel kefaret 5 sn; Tek Nefes'in özel kefareti 60 sn'dir. Kusursuz ilk
  hasarda koşulunu sıfırlar ve 30 sn hasarsız pencereyi yeniden kurar.
- K13'teki ayrıntılı yeni adlar esas alınır: ekol 2 Fay Hattı, 3 Demir Nöbet,
  4 Gölge Eş. Tüm ekol/prototip ID'leri korunur.
- K19 mevcut isabet/hasar paketini değiştirmez. Uzak oyuncunun ekol/damga
  metadata yayını motor PR'ında tipli GC sözleşmesiyle yapılacak; bu PR paket eklemez.
- K19'da anılan mağaza stili ücretli satış izni değildir: planın ücretli hiçbir
  şey yok kuralı korunur. Üçüncü stil ücretsiz sezon/kozmetik arşiv kanalındadır.
- Ekran parçacık bütçesi, ara besleme değerleri, Hatıra pasif tablosu, ısıl işlem
  katsayıları/pity ve gerçek damga seçenekleri tanımlanmadan runtime açılmaz.
- Temizlik-2 ile bağımsız doküman/veri PR'ı paralel ilerleyebilir; Temizlik-2
  ve motor/grafik uygulamaları ayrı main tabanlı PR'lardır. Bu teslim canlı faz kabulü değildir.

## 13 Ekim 2026 — K20 Mühür Kasası ve K21 Ekonomi

### K20 — Mühür Kasası ([#36](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/36))
- **Yuvalar:** Tek ekranda 14 yuva (6 Ekol, 3 Yemin, 4 Hatıra, 1 Yoldaş). Eski DS deste ekipman bölgesinde (122–135) tutulur. Kasa, `DRAGON_SOUL_INVENTORY` penceresini kullanır.
- **Yönetim:**
  - Arındırma: mühür → Mühür Tozu.
  - Besleme: deterministik, +0→+5.
  - Kilit: yanlışlıkla arındırma ve satışa karşı.
  - Dizilim: 3 isimli Armory; item kimliğine referans verir.
- **Vnum:** Mühürler 205000–205999, Mühür Tozu 59000 (#10'daki çakışma notu kapanır).
- **DS dönüşümü:** Item başına tek telafi kaydı tutulur; toz Malzeme Deposu bakiyesine yatırılır; orijinal satırlar arşivlenir (013).

### K21 — Ekonomi ve uzun ömür ([#37](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/37))
- **"Ham mal serbest, emek bağlı":** Ekol, Yemin ve Yoldaş mühürleri ile Hüner Damgası taslakları, mürekkep, toz ve malzemeler satılabilir. Mühür +1 beslemede, Yemin/Yoldaş mührü ilk takışta, ekipman Isıl İşlem 1+ ile bağlanır. Hatıra hesaba bağlıdır.
- **K12 güncellemesi:** Her damga seçeneği satılabilir bir **Damga Taslağı** ile açılır ve basımda tüketilir. Etki deterministiktir. Değiştirme Hüner Mürekkebi ile yapılır ve eski taslağın yarısı kesin olarak toz olarak geri döner.
- **Bağlı eşyayı çözme:** Bağlı eşya, pahalı ve oyunda kazanılan **Çözme Mührü** ile bir kez daha satılabilir hâle gelir. Mağaza güç satmaz.
- **Yutaklar:** %3 pazar vergisi + ilan ücreti, besleme ve Isıl İşlem bedelleri, ışınlanma ücreti, Çözme Mührü. Kaynaklar saatlik bütçeye bağlıdır (K17). Telemetri enflasyon alarmı verirse kaynak bütçesi ayarlanır.
- **Pazar Aynası+:** Fiyat geçmişi, **Alım Emri** (eşleşme atomik, teslim Posta Kutusu'na), alarm, kayıtlı arama, mühür/taslak filtreleri.
- **Uzun ömür:** 3–4 aylık sezonlar (karakter silinmez), yetişme bonusu, yatay güç (yeni taslak ve yemin), bot/RMT izleme.

## 14 Ekim 2026 — K22–K24 (Claude önerisi, kullanıcı "kararları sen öner" dedi)

Bu kararlar canlı veriyle değiştirilebilir başlangıç değerleridir. Hepsi flag arkasındadır.

### K22 — Hatıra tablosu (K10'un açık kalan değerleri)
- **Birim:** 16 **boss ailesi**. Örnek: Ork Reisi; ayrıca elit ve diriltilmiş sürümleri. Her vnum için ayrı Hatıra yoktur; aileyi ilk kesmek hesap için Hatırayı açar.
- **Pasif:** İki parçalı tek tema pasifi:
  1. O boss soyuna karşı güç (`ATTBONUS_<ırk>`)
  2. Temasına uygun direnç: buz → buz direnci, örümcek ve veba → zehir azaltma, ejderha → kritik direnci, generaller → delici vuruş direnci.
- **Kademe değerleri (Normal/Usta/Efsane):**
  - Soy gücü: %4/6/8
  - Genel canavar gücü (ırksız ailelerde): %2/3/4
  - Dirençler: %3/5/8
  - Zehir azaltma: %10/15/20
  - Normal vuruş direnci: %1/2/3
- **Kural:** 4 yuva; aynı Hatıra iki yuvaya takılamaz; değiştirme savaş dışında. Ticaret yok, kumar yok, item değil.
- **Kademe yükseltme:** Usta ve Efsane, K17 zorluk kademeleri gelince aynı aileyi o zorlukta kesmekle açılır. Kayıt yalnız yükselir.
- **Farklılaşma:** Nihor'un 24 statlı ruh havuzu ve nadirlik yükseltmesi yoktur. Koleksiyon, içeriği gezmeyi ödüllendirir.

### K23 — Isıl İşlem ekseni ve kademeler (K14'ün açık kalan katsayıları)
- **Isıl İşlem = mevcut +0..+9 yükseltme zinciri.**
  - Kırılma ve düşme yok (Zanaat Rotası).
  - Garanti eşiği: her başarısız deneme, adımın başarı yüzdesi kadar İlerleme Puanı ekler; 100'de sonraki deneme garanti olur. Bu yapıldı.
  - +10 adımı bütün eşya protolarına yeni satır gerektirdiği için sonraki içerik paketine bırakıldı; şu an tavan +9.
- **T1–T7 = eşya seviye bantları:**

  | Kademe | Seviye |
  |---|---|
  | T1 | 1–30 |
  | T2 | 31–60 |
  | T3 | 61–90 |
  | T4 | 91–120 |
  | T5 | 121–180 |
  | T6 | 181–240 |
  | T7 | 241–300 |

  - T6 ve T7 yalnız Efsane zorluk ödüllerinde düşer (içerik paketinde).
- **Efsun inceltme bütçesi:** Eşya başına 10 deneme (yapıldı). Kademeye bağlanması T6–T7 içeriğiyle birlikte değerlendirilecek.

### K24 — Alım Emri sırası
- Alım Emri (talep panosu → Posta Kutusu), offline pazarın V2 işlem altyapısı (journal, escrow, delivery; 006 şeması hazır) oyun koduna bağlandıktan **sonra** yapılır.
- Gerekçe: atomik eşleşme ve tek teslimat, aynı journal üzerinden kurulmalı. Mevcut doğrudan SQL'li satın alma akışı üzerine eklenirse kopyalama (dupe) riski doğar.
### K25 — Zindan zorluk katsayıları (K17'nin açık kalan değerleri)
- **Usta:** canavar hasarı ×1,5, etkin HP ×2,5.
- **Efsane:** canavar hasarı ×2,5, etkin HP ×6.
- Ödül çarpanı yok. Usta ve Efsane; Hatıra kademelerini (K22) ve T6–T7 kaynaklarını (K23) açar. Hedef süreler K17 tablosunda (1–3 / 3–5 / 6–10 dk).

### K26 — Başarımlar
- Sayaçlar sunucuda tutulur. Ödüller güç vermez: başarım puanı ve K21 ham malları (toz, taslak, mürekkep).
- Unvan ve kozmetik ödüller, gardırop ve unvan sistemiyle birlikte eklenecek.

### K27 — Düşme kaynakları (normal oynanış)
- **Metin taşı:** her kesimde 3–8 Mühür Tozu; %10 ihtimalle bir Damga Taslağı.
- **Normal canavar** (oyuncunun seviyesinin −15 ile +30 aralığında): %3 ihtimalle 1–2 toz.
- **Boss:**
  - 5–15 toz
  - %25 oyuncunun **kendi alt sınıfından** bir mühür (1/6 çekirdek)
  - %15 yemin, %15 taslak, %5 mürekkep, %5 yoldaş rolü
- **Kral boss:**
  - 10–30 toz
  - %40 kendi alt sınıf mührü
  - %20 yemin, %8 Ağır Yemin, %25 taslak, %10 mürekkep, %8 yoldaş rolü
  - Yalnız Usta ve Efsane zindanlarında %5 **Ustalık Yazıtı** (K6 Kahraman kaynağı).
- Bu item'lar normal düşme listesinden düşer: sahiplik, parti kuralları ve K18 temel ganimet aynen geçerlidir.
- Kumar arayüzü yok; oranlar sabit ve yazılıdır. Ekonomi raporu (`m2ops economy`) ile izlenir.

### K28 — Sezgi, Saat ve Kâşif
- **Sezgi:** Boss'la savaşırken 5 sn boyunca boss'tan hasar almamak bir yığın verir (en fazla 3, 8 sn). Boss telegraph sistemi (GFX-04) eklenince koşul, telegraph'tan kaçmaya genişletilir.
- **Saat:** K17 aşama hedefi süre sınırı içinde biterse, sonraki aşamanın ilk 20 sn'sinde lütuf aktif olur.
- **Kâşif:** Keşif seferi sistemi yerine "harita sırları": 30 sn'de bir, yakındaki metin taşının ya da boss'un yönü ve uzaklığı gösterilir.

## 22 Ekim 2026: K29–K31 (kullanıcı kararları, yeni oyun yönü)

Kaynak plan: zindan odaklı yeni mimari. Kopya kuralı güncellendi: rakip mekanikleri esinlenme olarak kullanılabilir; birebir isim, sayı, görsel ve akış yasak. Her uyarlama "Farkımız / neden daha iyi" bölümü taşır (AGENTS.md, VISION).

### K29: Rün Çemberi
Her rün kendi mekaniğini taşır (tetik + etki + sinyal). Oyuncu 6 rünü bir çembere dizer; komşular birbirinin sinyalini kullanır. Saldırı becerilerine ayrıca birer beceri rünü takılır. Rünler kullanıldıkça uyanır ve ikinci, sabit bir mekanik açılır. Rastgele çekiliş yok.

Hüner Damgaları (K12) beceri rünlerine katılır. Mühür çekirdeği sınıf kimliği olarak kalır. Ayrıntı: `docs/design/RUN_CEMBERI.md`.

### K30: Merkez şehir + zindan kapıları
- Oyunun merkezi tek bir şehir. Hizmet NPC'leri (zanaat, depo, pazar, rün atölyesi, görünüm salonu, görev panosu) yalnız burada.
- Zindanlar, yarık ve boss odaları şehirdeki kapılardan açılır.
- Açık dünya 1–300 arası 4–6 bölgeye iner: seviye, toplama, metin ve dünya boss'u için.
- Etkinlik, PvP ve test haritaları indeksten ve istemciden çıkar.

### K31: Yeni vnum dünyası
- Eski eşya kataloğu oyundan çıkar. Kullanılmış vnum'lar arşivde kalır, tekrar kullanılmaz.
- Yeni içerik temiz aralıklarda kurulur: rünler 300000–300999. Diğer aralıklar `docs/design/ITEM_CATALOG.md`'de tanımlanır.
- Oyun canlıda olmadığı için sahip dönüşümü gerekmez; test veritabanları yeniden kurulur.

### K32: Krallıklar kalkar (kullanıcı kararı, 2026-10-23)
- Herkes tek bir krallıkta: `WorldHub::SettlerEmpire` (1). Krallık seçme ekranı görünmez; sunucu her girişte krallığı olmayan veya başka krallıktaki hesabı bir kez bu krallığa alır ve karakterlerini şehre taşır (`QUERY_EMPIRE_SELECT`). Migration gerekmez.
- Krallık karşılaştıran kurallar (sohbet karıştırma, parti, lonca, bağırma) herkes aynı krallıkta olduğu için hiç tetiklenmez. Krallığı olmayan şehir NPC'leri tarafsızdır: dükkân ve arındırma "başka krallık" zammı uygulamaz.
- Başlangıç, oluşturma, geri çağırma ve arena dönüşü Yeşim Kapı'dır (`common/world_hub.h`).
- PvP açılmaz. Krallık armaları silinmez; ileride kozmetik olarak kullanılabilir.
