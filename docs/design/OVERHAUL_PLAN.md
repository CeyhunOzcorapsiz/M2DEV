# M2DEV — Büyük Revizyon Planı (canlıya çıkacak, uzun ömürlü PvE sunucu)

## Güncel karar önceliği — 12 Ekim 2026
[Issue #21](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/21) ve bütün yorumları
bu planın çelişen kararlarını değiştirir. K9–K19 için [karar kaydı](OVERHAUL_DECISIONS.md),
schema 3 tasarım verisi için [katalog](emblem/catalog-v2.json), dört katmanlı
kişisel efekt sözleşmesi için [VFX tasarımı](COMBAT_VFX_DESIGN.md) esas alınır.
Bu doküman/veri revizyonu Temizlik-2 ile bağımsız ilerler; runtime teslimi değildir.

## Context
Kullanıcı projeyi gerçek oyuncularla canlıya alacak ve sunucunun uzun ömürlü olmasını istiyor. Yükleyip incelettiği Nihor2 kaydında açılan bütün panellerin tek tek analiz edilmesini istiyor. Hedefler:
- Nihor/Celestial/Origins'ten esinlenmek, ama **her alanda farklı ve daha iyi** olmak. Diğer oyunlardan fikir alınabilir.
- Gereksiz eski sistemleri temizlemek. Her sistem için karar verilir: **kaldır / dönüştür / koru-güçlendir**.
- Amblem ve rün sistemleri gerçekten çalışmalı ve her birinin mekaniği ayrı ayrı tasarlanmalı.
- Önerilen QoL özellikleri uygulanmalı.
- Pencere boyutu, çözünürlük ve arayüz ölçeği oyuncu tarafından ayarlanabilmeli.

**Kaynaklar:**
- Kayıt: 180 kare, 9 temas tablosu ve 17 tam çözünürlüklü panel karesi.
- Codex'in analizi: PR #16, `NIHOR_VIDEO_ANALYSIS.md`.
- RPTRX PDF ve nihor2.com dökümü.
- Bu oturumda iki kod envanteri:
  - Eski sistemler
  - Beceri, mühür motoru ve hook noktaları

**Değişmeyen kurallar:**
- PvE only (`ENABLE_PVE_ONLY` açık).
- Ücretli hiçbir şey yok.
- DX9 içinde modernleştirme.
- Asset'ler mevcutlardan dönüştürülür.
- Mağaza güç satmaz.
- Codex geliştirir, Claude denetler. [KRİTİK] PR'lar review bekler.

**8 Ekim başlangıç kaydı (güncel GitHub durumu değildir):**
- Merge edildi: #1, #2, #3, #12, #13.
- Açık:
  - #15: elle review
  - #16: video analizi
  - #17: Sistem Merkezi
  - #4-#10: UI zinciri, main'e taşınıyor
  - #6: [KRİTİK]

Bu doküman onaylanınca `docs/design/OVERHAUL_PLAN.md` olarak repoya girer ve aşağıdaki görevlere bölünür.

---

## 1. Nihor panelleri tek tek → bizim cevabımız
| # | Nihor paneli (kare) | Gözlem | Nihor'un zayıflığı | M2DEV cevabı |
|---|---|---|---|---|
| 1 | Şehir ve HUD (5, 119) | FPS 14-19; ping 115-211 ms; yaklaşık 1.020 oyuncu; efekt yığını | Kalabalıkta motor tıkanıyor, zemin okunamıyor | GFX-03 performans mimarisi ve DÜNYA-01 işlevsel merkez (§6) |
| 2 | Sohbet (her karede) | Sürekli "[Shout][Auto] WTS/WTB/Auction" | Pazar var ama oyuncu bağırıyor; sohbet ölü | SOSYAL-01: Pazar sekmesi, ilan tahtası, flood sınırı (§7) |
| 3 | İsim satırı | "Lv. 1954 / 2000" | Sonsuz Paragon, sıralama gibi sergileniyor | Unvan, ekol simgesi ve koleksiyon rozeti; seviye ayrıntıda görünür |
| 4 | Upgrade Items çantası (8) | 10 sayfalık ayrı malzeme çantası | Ayrı pencere ve ayrı sayfa karmaşası | Malzeme Deposu: kategorili, aranabilir, zanaatta doğrudan kullanılır (§8) |
| 5 | Crafting Bench (10, 14) | 3 tezgâh; bantlar 1-5 / 6-7 / 8; **"Slots bricked"** sayacı; 8 tarif grubu; switchbot | Eşya **kalıcı bozulabiliyor** (bricking), tamiri ayrı bir kumar | **Zanaat Rotası:** bozulma yok. Eşya bütçesi (Last Epoch esinli), tek satır inceltme, sonuç aralığı önden gösterilir (§4.4) |
| 6 | Crafting listesi (39) | 14 kategori; rün tarifi 500 milyon yang + 4 malzeme; favori ve "craftable only" | Fiyatlar enflasyonu gösteriyor; kaynak bilgisi yok | Tarif kartında eksik malzeme ve **kaynak bağlantısı** (hedef ağı); ekonomi simülasyonuna bağlı fiyatlar |
| 7 | Prophecies (62, 69) | 7 slotlu raf; Lapis ile kör çekiliş; Auto ve **Gamba**; hedef tier I-VIII | Açıkça kumar ve otomatik döndürme | **Rota Sözleşmeleri:** oyuncu bir hedef ailesi seçer; sunucu kalıcı 2 teklif sunar; otomatik çekiliş yok (§4.6) |
| 8 | Highscores (81) | ~28 içerik; **zindanlar yaklaşık 1 dakikada bitiyor**; ilk 25'in tamamı 3 alt sınıf | İçerik değersizleşmiş, sınıf dengesi bozuk | Kısa farm zindanları (K17); içerik değeri ve saatlik ödül bütçesi; kademe/parti ligleri ve sınıf denge alarmı (§5) |
| 9 | Costume Book (89) | 284 beceri kostümü; 8 sınıf × beceri × 5 stil; önizleme | Büyük matris, boş başlangıç | Görünüm Arşivi: hesap genelinde açılır, transmog, 3B önizleme, kaynak gösterimi; güç vermez |
| 10 | Emblem Inventory (98) | 6 beceri amblemi, 6 kilitli destek; Quick Swap ×3; Skill/Aura/Ghost sekmeleri | Değişen beceri ve bedel panelde görünmüyor | **Build Atölyesi:** çekirdek/destek ayrımı, önce/sonra beceri kartı, rezonans, taslak karşılaştırma (§3) |
| 11 | Pet - Equipment (107) | Otomatik iksir 5 slot; zamanlayıcı 5/10/15 dk | Pet hizmetleri dağınık | Yoldaş Merkezi: tek pencerede rol, ekipman, toplama ve iksir; kilit sebebi gösterilir |
| 12 | Pet System (130) | 10 stat; stat başına 1 milyon, düğüm başına 10 milyon yang; Combat/Mastery/Skills/Expeditions | Sabit puan tablosu, rol etkisi görünmüyor | Rol yolları (Toplayıcı / Kâşif / Muhafız / Avcı); önce/sonra etkisi; yang yutağı korunur |
| 13 | Search / pazar (109-113) | Kategoriler; Ortalama/Beceri/yığın filtresi; ilanlarım; geçmiş | Fiyat geçmişi ve alarm yok | Pazar Aynası+: fiyat grafiği, alarm, kayıtlı arama, birim/toplam fiyat, satış asistanı (§8) |
| 14 | Userpanel ışınlanma (123) | Şehir/Seviye/Farm/Zindan/Diğer; önizleme; kanal; kısayol; kırmızı kilitli haritalar | Neden gidileceği yazmıyor | Keşif Haritası: hedef/materyale göre rota, kilit sebebi, favoriler (§6) |
| 15 | Daily Quests (137) | İtibar seviyesi; Paragon bandı; 15 tekliften 10 seçim; 5 yeniden atma; haftalık görev; itibar mağazası | İyi tasarım, ama sabit uzun grind | Yolculuk Panosu: seçilebilir hedefler, haftalık telafi, sabitlenebilir hedef, kaynak zinciri |
| 16 | Loot Tracker (145) | Yang, EXP ve shard için saatlik hız; değer; DPM; anlık görüntü | Ayrı ve kalabalık pencere | Seans Özeti: sessiz HUD çipi, kaynak bazlı sonuç, aynı süre karşılaştırması (mevcut `uiLiveLoot.py`) |
| 17 | Options / Interface (166) | Hasar kısaltma ve boyutu; emoji; "yeni eşyayı işaretle"; 6 drop penceresi stili; DPS Ölçer; Combo UI | Sekme ve kaydırma karmaşası, arama yok | UI-04: aranabilir ayarlar, profiller, geri alma (§9) |
| 18 | Options / Game (157) | **PvP modları** (Barış/Dost/Lonca/Serbest); istek filtreleri | PvP kalıntısı | PvP UI tamamen kaldırılır; istek filtreleri korunur |
| 19 | Options / Video (163) | Boss boyutu %186; diğer oyuncu efektleri; Effect Update LOD; Gece/Kar | Okunabilirlik ölçekle, performans oyuncuyla çözülmüş | GFX-01..04: telegraph dili, otomatik efekt bütçesi, ölçülmüş profiller |
| 20 | Options / Controls (178) | Takıldım, Zindana dön, Boss'a/Portala ışınlan, Tarif bul (Alt+C), Tezgâh (Alt+B), Amblem değişimi (Alt+1-3) | İyi; kısayol çakışma kontrolü yok | Aynı kısayol seti, çakışma çözümü ve gamepad desteği |

---

## 2. Eski sistemler: kaldır / dönüştür / koru
| Sistem | Durum (kod envanteri) | Karar | Gerekçe ve yöntem |
|---|---|---|---|
| **Simya (Dragon Soul)** | `DragonSoul.cpp` (1.248 satır), `dragon_soul_table`; ayrı 960 slotluk pencere; 2 deste; 5 derece × 5 adım × 7 güç; tablo yükleyici | **DÖNÜŞTÜR → Mühür Kasası** | Ayrı pencere, deste, ızgara ve tablo kodu mühür (6 sınıf + 3 yemin + 4 hatıra + 1 yoldaş rolü) envanterine taşınır. Derece ve adım rafinesi "Mühür seviyesi +0→+5 besleme"ye dönüşür. Simya taşı item'ları (110000-164999) migration ile mühür tozuna çevrilir; kayıp yok. |
| **Envanter** (2 sayfa × 45) | `bItemGrid` `BYTE`; kod 2 sayfa varsayıyor (`char_item.cpp:574/604`); istemci `c_Inventory_Page_Count=2` | **GÜÇLENDİR → 4 sayfa + kategori sekmeleri** | Grid `uint16`'ya çevrilir. Sayfa hesabı genelleştirilir. Ekipman `pos` değerleri migration ile kaydırılır [KRİTİK]. Tek tuşla sıralama eklenir. |
| Kemer envanteri | 16 slot, dereceyle açılır | KORU | Hızlı kullanım çubuğu olarak |
| Depo / Mall | `CSafebox` | Depo KORU + **hesap deposu** sekmesi; Mall → **Posta Kutusu** | Satış geliri ve ödüller kaybolmaz |
| Yerel (locale) dalları `LC_Is*` | 46 dosyada çalışma zamanı dalı | **KALDIR** | Tek yol kalır; davranış testleriyle doğrulanır |
| İstemci dilleri (17) ve `item_names_*` (15 dosya) | Çalışma zamanında kullanılmıyor | Sadece **TR + EN** kalır | Bakım yükü azalır |
| OX yarışması | `OXEvent.cpp` | **DÖNÜŞTÜR → Bilgi Yarışması** olayı | Wiki sorularıyla kozmetik ödül |
| Piyango | `lotto` | **KALDIR** | Kumar mekaniği vizyona aykırı |
| Balıkçılık / madencilik | `fishing.cpp`, `mining.cpp` | **DÖNÜŞTÜR → Yan meslekler** | Malzeme ekonomisine bağlanır; mini-oyun döngüsü korunur |
| Evlilik / düğün | `marriage.cpp`, `wedding.cpp` | **KALDIR** | Yerine arkadaş/lonca bağ bonusu (kozmetik) |
| At + binek (iki sistem) | `horse_rider` ve `UNIQUE_SPECIAL_RIDE` | **BİRLEŞTİR → tek Binek sistemi** | Savaşta ceza yok; gezinti, toplama ve keşif bonusu |
| Monark / kale | Kod yok, tablolar kalmış | **KALDIR** | DB temizliği |
| Üç yol savaşı, PK, düello, arena (PvP) | `threeway_war`, `pvp.cpp`, `arena.cpp` | **KALDIR** | PvE only; PK UI ve hizalama kaldırılır |
| Lonca savaşı | `guild_war`, `war_map` | **DÖNÜŞTÜR → Lonca Baskını** (PvE) | `war_map` instance ve skor tablosu altyapısı kullanılır |
| BattleArena | PvE dalga olayı | **DÖNÜŞTÜR → Savunma Dalgası** olayı | |
| Polymorph | 6 item | KORU → Dönüşüm koleksiyonu (kozmetik) | |
| Sezon etkinlikleri (Noel, Paskalya vb.) | `xmas_event`, `CreateQuestDropItem` (~350 satır sabit kod) | **DÖNÜŞTÜR → veri güdümlü etkinlik tablosu** | `event_table.txt` |
| `cw_*.py`, `uiparagon.py`, `uiauction.py`, test dosyaları, gönderilmiş `.pyc` | Hiç import edilmiyor | **KALDIR** | |
| **Eski Biyolog görevleri** `collect_quest_lv30-94` | **C++ biyologla aynı anda çalışıyor (açık)** | **KALDIR** | İlk iş; ekonomik açık |
| Ana ve yan hikâye görevleri (89 adet, 1-105) | 105 üstünde görev yok | **DÖNÜŞTÜR → 1-300 rehberli rota** | Kısa, ödüllü ve sistem tanıtan zincir |
| Alternative Arts | 7 mekanik çalışıyor, 6 kusur var | **DÖNÜŞTÜR → Mühür çekirdeklerine taşı** | §3.5 |
| item_proto çöpü | "By TMP4"; Almanca `ITEM_NONE` satırları; VIP/Tombola | **KALDIR** | Kullanılan vnum'lar doğrulanarak |
| Kısayol kopyaları ve ölü işleyiciler | `game.py` 334-344 ve 401-410; `xmas_*`, `lover_*`, 12 GuildWar handler'ı | **KALDIR** | |

---

## 3. Kadim Mühürler — 16 ekol × 6 = 96 mühür (her biri ayrı mekanik)
**Ortak kurallar** (Codex'in `emblem_build_rules.h` çekirdeği):
- 6 sınıf slotu; **tek aktif çekirdek**; aynı mühür iki kez takılamaz.
- 3+3 karışık build serbest. Rezonans 3'lüde küçük, 6'lıda büyük; 6'lı, 3'lünün üst sürümüdür (çarpan üst üste binmez).
- Her mühürde 2-3 roll satırı var; satırlar aşağıdaki aralıklardan atılır.
- **Roll İnceltme:** K14 zanaat bütçesinde tek satır; sonuç eskisinden kötüyse eski değer korunur, bütçe yine harcanır.
- **Besleme:** +0→+5; her seviyede roll tavanı +%5.
- PvP etkisi yok. Bütün AoE/çekme etkilerinde hedef sınırı var; boss ve metin çekilmez, sersemletme bağışıklığına uyulur.

**Destek rolleri** (her ekolde 5 destek; isimler ekole özel):
- **Odak:** hasar seçimi
- **Akış:** kaynak verimi
- **Ufuk:** alan/menzil, hedef sınırıyla
- **İvme:** ritim/CD, CD tabanıyla
- **Siper:** savunma

**Teknik hook noktaları** (bunlar `char_skill.cpp` ve `char_battle.cpp` satır numaralarıdır; `main.cpp:270` hariç):

| Hook | Satır |
|---|---|
| Ön doğrulama | :2529 |
| `k` hesabı | :2586 / :2069 / :1145 |
| CD | :2592 |
| SP | :2615 |
| Hedef bütçesi | :2597 |
| Hedef başı hasar | :1284-1430 |
| Durum etkisi | :1445 |
| Zincir | :1550 |
| Cast sonrası proc | :2717 |
| Tüm hasar | char_battle :1711 |
| Pulse | main.cpp:270 |
| Pasifler | `ComputePoints` (StarMap kalıbı) |

Formüller değil, **hesaplanmış tamsayılar** değiştirilir (`iAmount`, `iCooltime`, `iNeededSP`, `iDur`), çünkü `CSkillProto` nesneleri paylaşılıyor.

### 3.1–3.3 Savaşçı ve Bıçak Ninja — K13 çekirdek yeniden tasarımı
Prototip/ekol ID'leri korunur. Desteklerin Odak/Akış/Ufuk/İvme/Siper rolleri
değişmez; kaldırılan normal vuruş otomasyonu, toggle/ısı, artçı tekrar,
ışınlanma zinciri veya ölüm patlaması desteklerle geri eklenmez.
Her desteğin yeni çekirdekteki sayısal etkisi motor verisi/simülasyon review'ında
kesinleştirilir. Beceri ID'leri: Bedensel 1/2, Zihinsel 17/18/19/20, Bıçak 31/32/33/35.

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


### 3.4 Ninja — Okçu (grup 2; 46 Tekrarlanan Atış, 47 Ok Yağmuru, 48 Ateşli Ok, 49 Hafif Adım, 50 Zehirli Ok)
**Ekol 6: Avcı Gözü** — sabit duruş, keskin nişan (Nihor'daki zincir okun yerine)
Ekol 6–15 K13 gereği korunur. Ejderha Nefesi yanık yığını tavanı 5;
Fırtına Yükü'ne felç alanı eklenmez. Bunlar destek veya rezonansla aşılmaz.
- **Çekirdek: Nişan.**
  - Hareketsiz geçen her 0,5 sn 1 "Odak" verir; en fazla 6. Hareket edince yarısı kaybolur.
  - Tekrarlanan Atış (46) Odak sayısı kadar ek ok atar; son ok deler ve arkadaki 1 hedefe %50 vurur.
- **Odak — Nefes Tut:** 6 Odak'ta kritik şansı +%8-15.
- **Akış — Ok Tasarrufu:** Odak harcayan atışın SP'si −%15-30.
- **Ufuk — Delici Ok:** delme 1 yerine 2 hedef; ikincide %35.
- **İvme — Hızlı Göz:** Odak aralığı 0,5'ten 0,35-0,45 sn'ye iner.
- **Siper — Mesafe:** 600 birimden uzaktaki düşmandan alınan hasar −%5-10.

**Ekol 7: Tuzakçı** — alan kontrolü
- **Çekirdek: Ok Tuzakları.**
  - Ok Yağmuru (47) yere 1-3 tuzak bırakır; tuzak 6 sn sürer, en fazla 6 aktif tuzak olur.
  - Düşman yaklaşınca tuzak tetiklenir: %70-100 hasar ve 2 sn yavaşlatma (bağışıklığa uyar).
  - Zehirli Ok (50) tuzakları uzaktan patlatır; zehir yayar.
- **Odak — Keskin Diken:** tuzak hasarı +%10-18.
- **Akış — Geri Dönüşüm:** tetiklenen tuzak başına SP iadesi %5-10.
- **Ufuk — Geniş Ağ:** tetik yarıçapı +50-100; hedef sınırı 6.
- **İvme — Hazır Tuzak:** tuzak süresi +2-4 sn.
- **Siper — Kaçış Yolu:** tuzak tetiklenince 1 sn +%20 hareket hızı.

### 3.5 Sura — Silah (grup 1; 61 Parmak Darbesi, 62 Ejderha Dönüşü, 63 Büyülü Keskinlik, 64 Dehşet, 65 Büyülü Zırh, 66 Büyü Çözme)
**Ekol 8: Hayalet Kılıç** — tekrarlayan darbe (eski Void Blade'in düzeltilmiş hali)
- **Çekirdek: Yankı Kılıcı.**
  - Parmak Darbesi (61) bir hayalet kopya çağırır; kopya 0,8 sn sonra aynı hedefe %40-60 ile tekrar vurur.
  - Büyülü Keskinlik (63) aktifken 2 kopya çağrılır.
  - Kopya, efsunlardan gelen ek etkileri tekrar tetiklemez.
- **Odak — Keskin Hayalet:** kopya hasarı +%8-15.
- **Akış — Ruh Bağı:** kopya vuruşu SP'nin %2-4'ünü geri verir.
- **Ufuk — Yarık:** kopya darbesi 150 birim içinde en fazla 3 hedefe sıçrar.
- **İvme — Hızlı Yankı:** kopya gecikmesi 0,5-0,6 sn'ye iner.
- **Siper — Hayalet Zırh:** Büyülü Zırh (65) yansıtması +%3-6.

**Ekol 9: Borç Mührü** — lanet kaydı ve geri ödeme (Nihor'daki karanlık lanet yığınının yerine)
- **Çekirdek: Kara Defter.**
  - Büyü Çözme (66) en fazla 8 hedefe 6 sn "Borç" mührü basar. Mühürlüye verilen hasar kaydedilir.
  - Mühür bitince kaydın %20-30'u patlama olarak geri ödenir.
  - Mühürlü hedef ölürse mühür, kayıt sıfırlanarak en yakın hedefe geçer.
- **Odak — Faiz:** geri ödeme +%5-10 puan.
- **Akış — Tahsilat:** her geri ödeme SP'nin %3-6'sını verir.
- **Ufuk — Kefil:** mühür sınırı 8'den 10-12 hedefe çıkar.
- **İvme — Vade:** mühür süresi 6'dan 4-5 sn'ye iner (daha sık ödeme).
- **Siper — Teminat:** mühürlü hedeflerden alınan hasar −%5-10.

### 3.6 Sura — Kara Büyü (grup 2; 76 Karanlık Vuruş, 77 Ateş Vuruşu, 78 Ateş Hayaleti, 79 Karanlık Koruma, 80 Hayalet Vuruş, 81 Karanlık Küre)
**Ekol 10: Kor Halkası** — alan hazırla ve patlat (Abyssal Nova burada; eski yanlış alt sınıf kusuru düzelir)
- **Çekirdek: Kor Alanı.**
  - Ateş Vuruşu (77) 400 birimlik bir kor halkası bırakır; 5 sn sürer, 0,5 sn'de bir %20-30 vurur.
  - Karanlık Küre (81) halkaya düşerse halkayı tüketir; kalan süreye göre %150-220 patlama yapar.
  - Aynı anda en fazla 2 halka olur.
- **Odak — Kara Alev:** patlama +%10-18.
- **Akış — Kor Emme:** halkada duran büyücü saniyede SP'nin %1-2'sini yeniler.
- **Ufuk — Genişleyen Kor:** yarıçap +60-120; en fazla 12 hedef.
- **İvme — Kalıcı Kor:** halka süresi +1-2 sn.
- **Siper — Isı Perdesi:** halkanın içinde alınan hasar −%5-8.

**Ekol 11: Ruh Kafesi** — yörüngede dönen koruyucu ruhlar
- **Çekirdek: Yörünge Ruhları.**
  - Ateş Hayaleti (78) 1-3 yörünge ruhu çağırır; her biri 1 sn'de bir, en yakın hedefe %35-50 vurur.
  - Karanlık Koruma (79) aktifken emilen hasar ruh yükü olur; 5 yükte ruh güçlenir: 3 sn boyunca vuruşları %200 olur.
- **Odak — Alevli Ruh:** ruh hasarı +%8-15.
- **Akış — Ruh Beslemesi:** ruh vuruşu SP'nin %1-2'sini verir.
- **Ufuk — Geniş Yörünge:** ruh menzili +150-250.
- **İvme — Hızlı Ruh:** ruh aralığı 0,7-0,85 sn'ye iner.
- **Siper — Ruh Kalkanı:** her aktif ruh alınan hasarı −%2-3 düşürür; tavan %9.

### 3.7 Şaman — Ejderha (grup 1; 91 Uçan Tılsım, 92 Ejderha Atışı, 93 Ejderha Kükremesi, 94 Kutsama, 95 Yansıtma, 96 Ejderha Yardımı)
**Ekol 12: Ejderha Nefesi** — yanığı biriktir, nefesle tüket (Nihor'daki totem ve meteorun yerine)
- **Çekirdek: Kor Nefes.**
  - Ejderha Atışı (92) yanığı "Kor" yığını yapar; en fazla 5.
  - Ejderha Kükremesi (93) ileri doğru 60°'lik bir koni olur; koni içindeki Kor yığınlarını tüketir. Yığın başına %25-35 ek patlama.
- **Odak — Yakıcı:** yığın patlaması +%8-15.
- **Akış — Ateş Kalbi:** tüketilen yığın başına SP iadesi %3-5.
- **Ufuk — Geniş Nefes:** koni açısı 60'tan 75-90°'ye çıkar; en fazla 12 hedef.
- **İvme — Kızgın Kor:** yanık tik aralığı −%20-30.
- **Siper — Ejderha Pulu:** Kutsama (94) aktifken normal hasar direnci +%3-6.

**Ekol 13: Muska Ağı** — alan geometrisi
- **Çekirdek: Bağlı Muskalar.**
  - Uçan Tılsım (91) isabet ettiği hedefe muska yapıştırır; muska 6 sn sürer, en fazla 6 olur.
  - 400 birim içinde 3 muska olunca aralarında bir üçgen alan oluşur; alanın içindekilere 0,5 sn'de bir %25-35 vurur.
- **Odak — Keskin Bağ:** alan hasarı +%8-15.
- **Akış — Muska Hazinesi:** alan oluşunca SP'nin %5-8'i geri gelir.
- **Ufuk — Uzun İp:** bağ mesafesi 400'den 500-600'e çıkar.
- **İvme — Hızlı Yazım:** Uçan Tılsım CD −%10-20.
- **Siper — Koruyucu Muska:** alanın içindeyken alınan hasar −%4-8.

### 3.8 Şaman — İyileştirme (grup 2; 106 Şimşek Atma, 107 Şimşek Çağırma, 108 Şimşek Pençesi, 109 İyileştirme, 110 Çabukluk, 111 Yüksek Saldırı)
**Ekol 14: Fırtına Yükü** — zincirde yük biriktir
- **Çekirdek: Aşırı Yük.**
  - Şimşek Pençesi (108) her sekmede hedefe 1 "Yük" verir; en fazla 4.
  - Şimşek Çağırma (107), Yük'ü 3 ve üzeri olan hedeflerde aşırı yük patlaması yapar: %80-120 ve 1 sn sersemletme (bağışıklığa uyar).
  - Eski Chain Lightning Art'ı buraya taşınır; 8 hedef sınırı ve `battle_is_attackable` kontrolüyle.
- **Odak — Yüksek Gerilim:** patlama +%8-15.
- **Akış — Topraklama:** patlama başına SP iadesi %4-8.
- **Ufuk — Uzun Sekme:** sekme sayısı +1-2.
- **İvme — Şarj:** Şimşek Pençesi CD −%10-20.
- **Siper — Statik Kalkan:** aktif Yük başına yakın hasar −%1; tavan %6.

**Ekol 15: Yaşam Akımı** — parti destek ekolü (rakiplerde olmayan özgün bir rol)
- **Çekirdek: Akım Bağı.**
  - İyileştirme (109) ve Çabukluk (110), parti üyesine 10 sn'lik bir "Akım" bağı kurar; en fazla 4 üye.
  - Bağlı müttefiklerin verdiği hasarın %3-5'i şamanda "Akım yükü" olarak birikir.
  - Şimşek Atma (106) yükü boşaltır: hasar ya da müttefiklere kalkan (seçim, 1 sn içinde ikinci basışla).
- **Odak — Güçlü Akım:** yük dönüşümü +%1-2 puan.
- **Akış — Ortak Nefes:** bağlı müttefiklerin SP maliyeti −%5-10.
- **Ufuk — Geniş Bağ:** bağ menzili +300-600.
- **İvme — Hızlı Bağ:** bağ süresi +3-5 sn.
- **Siper — Paylaşılan Kalkan:** kalkan değeri +%10-20.

### 3.9 Rezonans
- 3'lü ana kaynak sınırına +1, 6'lı çekirdeğe ustalık verir; çarpan üst üste binmez.
- K13 0–5 çekirdek/ustalıkları ve korunmuş 6–15 K7 kayıtları schema 3 katalogdadır.
- Yeni çekirdeklerde kaynak eşlemesi motor review'ında kesinleştirilir; K13'ün
  açık hedef/vuruş tavanları kendiliğinden yükseltilmez. Normal vuruştan otomatik
  Üç Yönlü ve ısı/toggle davranışları iptaldir.

### 3.10 Yeminler, Hatıralar ve Yoldaş Rolü
Eski aura/ruh stat havuzları ve yoldaş stat/EXP çarpanları **iptal**.
- **K9 Yemin Mühürleri:** 3 yuva, en fazla 1 Ağır Yemin. Koşul/lütuf/kefaret,
  sabit +0/+5 değerler, +0→+5 besleme ve sıfır RNG. Genel kefaret 5 sn;
  Tek Nefes özel olarak 60 sn. On bir yeminin tam tablosu karar kaydında ve katalogdadır.
  Sunucu koşul hesaplar; HUD GC::EMBLEM_STATE kullanır. Parti üyeliği/mesafe pulse'ta,
  Sezgi kaçınması telegraph olay ID'si ve sunucu hasar kaydında doğrulanır.
- **K10 Hatıralar:** 4 yuva; ilk boss kesimi hesap genelinde açar. Boss temasına
  bağlı tek pasif Normal/Usta/Efsane kesimleriyle yükselir; ticaret ve sandık kumarı yok.
- **K11 Yoldaş Rol Mührü:** tek yuva. Toplayıcı menzil/öncelik, Kâşif sefer/sır,
  Muhafız 10 sn'de küçük kalkan, Avcı işaretli hedefe saldırı. Stat/EXP çarpanı yok.
- Toplam yerleşim: **6 sınıf + 3 yemin + 4 hatıra + 1 rol = 14**. Hatıra koleksiyonu
  hesap genelidir; item/slot ve göç sözleşmesi gelecekteki [KRİTİK] kasa PR'ında kesinleşir.

### 3.11 Teknik: Mühür motoru
- `alternative_arts.cpp` → **`emblem_engine.{h,cpp}`**, `ENABLE_EMBLEM_V2` flag'i ile:
  - **Veri:** `emblem_proto.txt`. Her mühür için id, sınıf, grup, ekol, rol, davranış kodu, roll satırları ve sınırlar.
  - **Davranış handler'ları:** 16 çekirdek ve yaklaşık 20 ortak destek handler'ı. Örnekler:
    - `RESOURCE_BUILD`, `RESOURCE_SPEND`
    - `ECHO_HIT`, `MARK_GROUND`
    - `CHAIN_TRANSFER`, `FIELD_TICK`
    - `SP_REFUND`, `CD_SCALE`, `RADIUS_SCALE`, `TARGET_CAP`
    - `DMG_TAKEN_SCALE`
  - **Durum:** oyuncu başına `EmblemState`. Bellekte tutulur; kalıcı değildir; harita değişimi ve ölümde temizlenir.
- **Arts'ın 6 kusuru giderilir:**
  1. Abyssal Nova yanlış alt sınıfa bağlıydı.
  2. Çekme ve AoE'de hedef sınırı ve `battle_is_attackable` kontrolü yoktu; boss da çekilebiliyordu.
  3. Earthshaker sersemletme bağışıklığını yok sayıyordu (`SkillAttackAffect` kullanılacak).
  4. Momentum ve Frenzy, DoT'ları ve kendi hasarını da büyütüyordu.
  5. Yorumda yanlış beceri numarası yazıyordu.
  6. `art_vfx` istemcide işlenmiyordu.
- **Kalıcılık:** mühürler item olarak durur (`ITEM_EMBLEM`), Mühür Kasası penceresindedir (eski DS penceresi). Roll satırları `attr`, seviye `socket` alanında tutulur [KRİTİK].
- **Pulse:** sadece aktif mühürü olan oyuncular kümesi gezilir; herkes değil.
- **HUD:** K3/K9 tipli GC::EMBLEM_STATE ile kaynak/yığın/süre/yemin; eski art_hud/art_vfx chat kanalları motor PR'ında kaldırılır. K19 uzak build metadata yayını aynı motor PR'ında iki uçta tanımlanır.
- **Test:** `tools/tests/phase5/` her handler için birim testi; `tools/emblem_sim.py` 16 ekolün DPS, alan temizleme, tek hedef ve metin puanlarını hesaplar.

---

## 4. Hüner Damgaları — deterministik beceri ağacı (K12)
Göksel Yazıtlar adı ve rastgele pasif/iki rastgele teklif uygulaması iptal.
- Her saldırı becerisi için **3 kademe, her kademede 2 seçenekten 1'i** seçilir.
  Buff için eski üç yuva kuralı geçerli değildir; yeni kapsam saldırı becerileridir.
- Güç/Ritim/Alan/Odak seçenek aileleri korunur. Kademeler Yıldız Haritası mitik
  düğümleriyle açılır; tekrar seçim yang + Hüner Mürekkebi ile, sıfır RNG.
- Seçim ve maliyet atomik; player_skill_mark tablosu, tipli CG/GC ve GD/DG gelecekte
  [KRİTİK] PR. Henüz migration yok; numara PR açılırken belirlenir.
- K6 Ustalık: alt sınıf becerilerine +2, etkin seviye tavanı 50. 41–50 güç tablosu
  ayrı doğrulanır. K19 her damga ailesine görsel değiştirici bağlar.
- Aşağıdaki aile havuzları adaydır; beceri başına iki kesin seçenek ve sayısal denge
  motor/damga review'ında tanımlanır. Oyuncuya pasif çekilişi yapılmaz.

### 4.1 Güç ailesi
| Damga adayı | Mekanik | Hook | Sınır |
|---|---|---|---|
| Keskin Yazı | Beceri hasarı +%6-10 | :1284 iAmount | |
| Kırıcı Yazı | Bu beceri kritik olunca +%10-15 kritik hasar | crit :1864 | |
| Avcı Yazısı | Bu beceri metin ve boss'a +%5-8 | :1284 hedef tipi | |
| Kan Bedeli | SP yerine HP harcar (`iNeededSP` → HP, :2618 bayrağı); +%12 hasar | :2615 | HP %20'nin altına düşmez |

### 4.2 Ritim ailesi
| Damga adayı | Mekanik | Hook | Sınır |
|---|---|---|---|
| Kısa Nefes | CD −%8-12 | :2592 | CD tabanı 1 sn |
| Çift Şarj | CD yerine 2 şarj (şarj başına CD ×1,4) | `TSkillUseInfo` şarj sayacı | Saldırı becerileri |
| Akıcı Hareket | Bu becerinin döküm hızı +%10-20 | `ComputeCooltime` | |
| Tasarruf | SP −%12-18 | :2615 | |

### 4.3 Alan ailesi
| Damga adayı | Mekanik | Hook | Sınır |
|---|---|---|---|
| Geniş Yazı | Sıçrama yarıçapı +%20-35 | :1114 | |
| Uzun Yazı | Menzil +150-300 | :2041 | Menzilli beceriler |
| Çoklu Yazı | Hedef bütçesi +1-2 | :2597 / :3700 | Tavan +2 |
| Ek Vuruş | Hedef başına +1 vuruş, %60 hasarla | `HitOnce` :69 | Çok vuruşlu becerilerde yok |

### 4.4 Odak ailesi (ekol ile bağlantılı)
Odak ailesi ekol kaynağına bağlı deterministik seçenekler sunar; her becerinin üç kademeli ağacında yer alır. Eski bağımsız rastgele yazıt yuvaları kullanılmaz.
- Yalnızca o ekolün çekirdeği takılıysa etki eder; değilse damga **gri görünür ve sebebi yazılır**.

### 4.5 Ustalık yazıtı
Alt sınıfın bütün becerilerine +2 seviye; etkin seviye tavanı 50. Kahraman zindanı drop'u.

### 4.6 Kehanet yerine: Rota Sözleşmeleri
- Oyuncu bir aile seçer: Av, Zanaat, Gelişim, Loot, Demircilik, Zindan.
- Sunucu kalıcı 2 sözleşme teklifi sunar. Sözleşmenin net bir hedefi, süresi ve ödülü vardır.
- Kör çekiliş ve "Gamba" yoktur.
- Ödüller Nihor'daki faydalı kehanetlerin işlevsel karşılıklarıdır, isimleri farklıdır. Örnekler:
  - Garanti mühür sandığı
  - Ödül ×2
  - Demircilikte malzemesiz bir deneme

---

## 5. İlerleme, içerik ve denge
1. **1-300:** 60-90 dakikalık rehberli rota. 89 eski görev, sistemleri tanıtan kısa bir zincire dönüştürülür. F5 Keşif Haritası.
2. **Paragon 0→1000 ve Yıldız Haritası:** mevcut plan aynen. Ek olarak mitik Hüner Damgası düğümleri (her takımyıldızda 2).
3. **İçerik merdiveni:**
   - Düşük zindanlar → Koloni → Taliko karşılığı (P350) → Zodyak → Maymun Tanrı (P650) → Kahraman (P1000) → Takım Seferi.
   - **K17 süreleri:** uygun ekipmanla Normal farm 1–3 dk, Usta 3–5 dk,
     Efsane/haftalık zirve 6–10 dk. Eski 5–12 dk ve "1 dakikada bitmemeli" kararı iptal.
   - Anahtar/sütun/kapı avı yok; aşama mob/metin/süre hedefi HUD'da. Tamamlanınca
     1,5 sn otomatik geçiş; parti "bekle" düğmesi ve ayardan kapatma.
   - Boss hazır açık alanda; tek kısa telegraph/öncelikli hedef, eritmek serbest.
     Tek ödül ekranı ve "Tekrar gir"; bilet/cooldown sunucuda kontrol edilir.
   - Haftalık mutatör opsiyonel; çarpan sadece materyal/EXP. Kademe ve 1 / 2–3 / 4–5
     parti boyutu ligleri ayrı. Sınıf yığılmasında denge alarmı.
   - Ödül giriş başına değil **saatlik verim bütçesi**: bilet, cooldown, günlük tam
     ödül sonrası azalan getiri. Telemetri ve simülasyonla doğrulanır; Saat Yemini bu süreleri kullanır.
4. **Denge:** `emblem_sim.py` ve gerçek seans telemetrisiyle her ekolün PvE puanı ölçülür. Sıralamada tek bir sınıfın baskın olması "denge alarmı" sayılır.
5. **Kadim Geçitler:** modifikatörlü harita ağı, infüzyonlar, haftalık mutatör; PvE sıralaması.

### 5.1 Eşya, bölge eşiği ve sayı okunabilirliği
- K14: tek **Isıl İşlem 0–10** temel stat ve efsunu birlikte büyütür. Başarısızlık
  düşürmez/kırmaz, İlerleme Puanı verir; dolunca sıradaki deneme garantidir.
  T1–T7, T6–T7 yalnız Efsane kaynaklarından. Tek satır inceltmede kötü sonuç
  eskisini düşürmez ama bütçe harcanır. Katsayı/pity saatlik ekonomi review'ında belirlenir.
- K15: Direnç Eşiği altında −%20/−%40/−%60 kademeleri; hasar asla sıfırlanmaz.
  Harita seçimi/Keşif Haritası eksik kademeyi gösterir; Paragon kapısı yalnız erişimdir.
- K16: HP int32 Seçenek A, 1,25 B / 3,4 Mn gibi sayılar ve tam sayı modu.
  Kritik/ekol renk+ikon ile, ölçer ve Seans Özeti aynı biçimle gösterilir.

## 6. Grafik ve dünya (DX9 içinde)
- **GFX-01 Post-process:** LUT, ton eşleme, bloom, FXAA, vinyet. `GrpPixelShader.cpp` kalıbıyla yapılır; UI bu geçişlerin dışında kalır.
- **GFX-02 Atmosfer:** harita başına sis, gün-gece, hava; biyom paletleri.
- **GFX-03 Performans:**
  - LOD, görünür oyuncu sınırı, örnekleme, pet ve dükkanların toplu gösterimi.
  - Kalabalıkta hareket paketi seyreltme [KRİTİK].
  - Hedef: 1.000 oyunculu merkezde 60 FPS (önce/sonra ölçülür).
- **K19 kişisel isabet dili:** [COMBAT_VFX_DESIGN](COMBAT_VFX_DESIGN.md) ve taslak `vfx_profile.txt`; 8 alt sınıf × 2 ekol × damga × durum. ENABLE_COMBAT_VFX, rakip asset yok.
- **GFX-04 Okunabilirlik:** efekt öncelik sırası ve bütçesi; telegraph asla kapatılamaz; hasar sayısı stili.
- **GFX-05 Asset dönüşümü:** mevcut Celestial ve resmi asset'ler; kaynak/lisans tablosu.
- **DÜNYA-01 Merkez şehir:** pazar avlusu, zanaat mahallesi, geçit meydanı, yoldaş bahçesi; dükkanlar sokak tezgâhlarında.
- **DÜNYA-02 Dünya olayları:** istila, metin yağmuru, boss gelişi; kooperatif ve paylaşılan ödül.
- **DÜNYA-03 Kamera:** geniş yakınlaştırma, saydamlaşma, boss çerçeveleme.

## 7. Sosyal
- **SOSYAL-01:** Sohbet sekmeleri (Genel, Grup, Lonca, **Pazar**, Sistem); ilan tahtası; flood sınırı sunucuda [KRİTİK].
- **SOSYAL-02:** İsim satırında unvan, ekol ve rozet.
- **SOSYAL-03:**
  - Grup bulucu ve loot kuralları.
  - Lonca Baskını (eski war_map'ten).
  - Lonca projeleri; kozmetik ödüllü.
- Arkadaş ve lonca durumu; engelleme ve sessize alma; spam filtresi.

## 8. QoL paketi (hepsi uygulanacak)
- **K18 temel ganimet:** herkes için otomatik toplama; ENABLE_LOOT_FILTER ile
  kategori/nadirlik, materyaller Malzeme Deposu'na; Ganimet sohbet sekmesinde özet.
  Toplayıcı rolü erişim kapısı değildir; yalnız menzil ve önceliği iyileştirir.
- **Envanter:**
  - 4 sayfa ve kategori sekmeleri; tek tuşla sıralama.
  - Malzeme Deposu ve hesap deposu.
  - Eşya kilidi; toplu işlem; karşılaştırma tooltip'i.
  - Çöpü otomatik yang'a çevirme filtresi.
- **Oynanış:**
  - Build profilleri (ekipman, mühür ve beceri dizilimi tek tuşla).
  - Buff otomatik tekrarı (sunucu kontrollü).
  - Ölüm analizi; DPS ölçer; antrenman kuklası.
- **Gezinme:**
  - Favori ışınlanmalar.
  - Mob bilgisi (element, zayıflık, değerli drop'lar).
  - Büyük harita işaretleri.
  - HUD'da sabitlenmiş 3 hedef.
  - Dünya olayı bildirimi.
- **Ekonomi:**
  - Fiyat geçmişi, alarm, kayıtlı arama, satış asistanı.
  - Ticaret özeti ve değişiklik iptali.
  - **Posta Kutusu.**
- **Kozmetik:**
  - Gardırop/transmog, unvanlar.
  - Fotoğraf modu.
  - Uzun vadede kişisel oda.
- **Yeni ve geri dönen oyuncu:**
  - Rehberli ilk saat.
  - "Ne yapmalıyım?" paneli.
  - Yetişme bonusu.
  - Wiki ve simülatör.
- **Motivasyon:**
  - Başarımlar.
  - Ücretsiz sezon yolculuğu.
  - PvE sıralamaları.
  - Haftalık zirve içerik.

## 9. Ayarlar ve görüntü
- **Pencere:**
  - **Kenarlardan sürükleyerek boyutlandırma.** `WM_SIZING` / `WM_SIZE` → cihaz sıfırlama ve UI yeniden yerleşimi.
  - Pencereli / kenarlıksız / tam ekran modları.
  - Çözünürlük listesi.
  - Çoklu monitör; konum hatırlama.
- **UI ölçeği** %100 / 125 / 150. Fare seçimi, tooltip ve kırpma testi geçmeden bu seçenekler açılmaz.
- **Ayar menüsü:**
  - Aranabilir ayarlar; profiller; Uygula/İptal/Varsayılan.
  - "Yeniden başlatma gerekir" etiketi.
- **Kısayollar:** çakışma çözümü ve gamepad desteği.
- **Bağlantı:**
  - Bağlantı kopunca otomatik yeniden bağlanma; zindan korunur [KRİTİK].
  - Hızlı kanal değişimi.

## 10. Canlıya çıkış ve uzun ömür (live-ops)
- **Güvenlik:**
  - Sunucu otoriter; her ekonomik işlem atomik ve günlüğe yazılır.
  - Bot ve hile tespiti: hareket ve hız tutarlılığı, otomatik kalıp analizi.
  - GM araçları ve işlem günlüğü.
- **Operasyon:**
  - Otomatik DB yedeği ve geri yükleme provası.
  - Sağlık izleme: syserr, oyuncu sayısı, gecikme.
  - Bakım duyurusu; sürümlü yamalayıcı.
  - Sunucu altyapısı ve barındırma kararı kullanıcıya ait.
- **Ekonomi telemetrisi:**
  - Yang ve malzeme kaynak/yutak paneli.
  - Haftalık rapor; enflasyon alarmı.
- **İçerik akışı:**
  - Sezon takvimi: mutatör, ekol dengesi, kozmetik.
  - Veri güdümlü etkinlik tablosu.
  - Yeni içerik flag arkasında hazırlanır.
- **Çıkış sırası:**
  1. Kapalı alfa (iç test)
  2. Kapalı beta (davetli, sıfırlamalı)
  3. Açık beta (karakterler korunur)
  4. Lansman
- **Topluluk:** hata bildirimi ve oyun içi geri bildirim; yama notları oyun içinde.

---

## Uygulama sırası (Codex görevleri; [K] = [KRİTİK], Claude review'ı gerekir)
| Sıra | Paket | İçerik |
|---|---|---|
| 0 | Temizlik-1 | Eski biyolog görevleri [K: ekonomi açığı]; `cw_*`, uiparagon ve test dosyaları; kopya kısayollar; PvP UI; ölü işleyiciler |
| 1 | Temizlik-2 | `LC_Is*` dalları; dil dosyaları TR/EN'e iner; item_proto çöpü [K]; monark/piyango/evlilik kaldırma [K: DB] |
| 2 | Ayarlar | Pencere boyutlandırma, ölçek, aranabilir ayarlar, yeniden bağlanma [K] |
| 3 | Envanter | 4 sayfa ve `uint16` grid [K: migration]; sıralama; Malzeme ve hesap deposu [K]; Posta Kutusu [K] |
| 4 | Mühür Kasası | DS penceresi → mühür envanteri; DS item dönüşümü [K: migration] |
| 5 | Mühür motoru | `emblem_engine`: önce savaşçının 4 ekolü (24 mühür), sonra 3 sınıf × 4 ekol; Arts kusurları; simülatör [K] |
| 6 | Hüner Damgaları | Mitik düğümler, deterministik 3×2 seçim, `player_skill_mark` [K], 4 aile, beceri seviyesi 50 [K] |
| 7 | Zanaat Rotası | Eşya bütçesi, tek satır inceltme, bozulma yok, kürler [K] |
| 8 | İçerik | Rota Sözleşmeleri, zorluk kademeleri, Kadim Geçitler, Lonca Baskını, dünya olayları [K: ödüller] |
| 9 | Grafik | GFX-03 → 01 → 04 → 02 → 05; DÜNYA-01..03 |
| 10 | Sosyal ve QoL | Sohbet ve pazar [K]; grup bulucu; build profilleri; başarımlar; gardırop |
| 11 | Live-ops | Yedek, izleme, ekonomi paneli, bot tespiti, GM araçları; beta planı |

## Doğrulama
- **Her PR:**
  - CI (Linux derleme ve migration) yeşil olmalı.
  - Yerel MSVC istemci ve sunucu derlemesi geçmeli.
  - [K] PR'larda Claude derin review yapar:
    - Dupe, yarış ve relog senaryoları
    - Paket boyutlarının eşleşmesi
    - Ayrı DB'de migration ve veri koruma kontrolü
- **Mühür ve yazıt:**
  - Her handler için birim testi.
  - `emblem_sim.py` raporu: 16 ekolün hepsi en az bir içerik türünde ilk 3'te olmalı.
  - Antrenman kuklasında test sunucusu logu ile gerçek hasar doğrulanır.
  - Boss/metin çekilmediği ve sersemletme bağışıklığına uyulduğu test edilir.
- **Envanter ve Mühür Kasası migration'ı:**
  - Gerçek veri kopyası üzerinde önce/sonra item sayısı ve konumu karşılaştırılır.
  - Eski DS item'ları tozla eksiksiz karşılanmış olmalı.
- **Grafik:** aynı sahnede FPS tablosu; kapalı profil eski görünümle aynı kalmalı.
- **Canlıya çıkış öncesi:**
  - Kapalı betada 2 hafta ekonomi telemetrisi.
  - Yük testi: sahte 1.000 istemci.
  - Yedekten geri yükleme provası.
