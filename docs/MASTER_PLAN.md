# M2DEV — Tüm Oyun Master Planı (Nihor2 × Celestial uyarlaması, PvE odaklı)

15 Ekim 2026 kullanıcı kararı: [Unity ve PvE dönüşüm planı](design/UNITY_PVE_TRANSITION_2026-10-15.md)
hedef istemciyi Unity olarak belirler; eski içerik temizliği, GM test alanı, seçilebilir UI ve gerçek grafik ayarlarının
uygulama sırası [dönüşüm görev kaydındadır](tasks/overhaul/unity-pve-transition.md).
Bu karar PvE ve K kararlarını korur; eski istemciye büyük görsel yatırım sırasının yerini alır.
Belge onayı, sistemlerin uygulanmış veya canlı testlerinin geçmiş olduğu anlamına gelmez.

12 Ekim 2026: [Issue #21 K9–K19](design/OVERHAUL_DECISIONS.md) eski çelişen mekanikleri iptal eder; bu belgedeki eski aura/ruh/rün/ekol tanımları tarihsel referanstır. Güncel zindan süreleri K17, kişisel VFX son K19 yorumudur.
Tasarım ölçütü: [M2DEV Vizyonu](design/VISION.md). Her faz bu vizyona göre değerlendirilir.

2026-10-08 kullanıcı onayı: [Büyük Revizyon Planı](design/OVERHAUL_PLAN.md)
bu belgenin eski uygulama sırasının ve çelişen mekaniklerinin yerini alır.
Yeni sıra ve kabul kapıları [revizyon görevlerinde](tasks/overhaul/README.md).
Eski faz belgeleri referans olarak kalır; tamamlandı kanıtı sayılmaz.

## Context
Faz A (offline shop dupe + Yıldız Haritası düzeltmeleri) bitti ve `fix/phase-a-critical` branch'inde duruyor. Kullanıcı iki şey istiyor:
1. Her şeyin GitHub'a gönderilmesi.
2. Tüm oyun için çok detaylı bir plan.

Plan dört kaynağın tamamına dayanıyor:
- RPTRX'in 223 sayfalık Jinteia rehberi (PDF)
- nihor2.com: 96 sınıf amblemi, 58 rün/pasif, 25 aura, 24 spirit, 3 companion, Pet Mastery ağacı (66 düğüm), 5 Daevanion ağacı, Chest Gamble ve Loot Analyzer
- `REHBER_DATA_YEDEK.md` ve `index_YEDEK.html` (1-300 rotası, envanter yanı 12 sistem, HUD, ayarlar)
- YouTube başlıkları: Dragon Shaman totem/burn showcase, "Great Portal(20)" showcase, server showcase

Önceki YouTube referanslarında yalnız başlıklar incelenmişti. 8 Ekim 2026'da kullanıcı tarafından verilen 179,6 saniyelik yerel Nihor kaydı görsel olarak incelendi. [Zaman damgalı analiz](design/NIHOR_VIDEO_ANALYSIS.md) ve [faz görevleri](tasks/design-01-nihor-video-modernization.md) bu planı tamamlar. Kayıt şehirde sistem ekranlarını gösterir; bütün oyun mekaniklerini, boss savaşını veya backend davranışını kanıtlamaz.

**Kullanıcı kararları:**
- **İlerleme:** Yıldız Haritası kalır ve Paragon eklenir. Nihor'daki içerik kapıları Paragon seviyelerine bağlanır.
- **Amblem / rün / aura:** Nihor mekaniği temel alınır, ama daha farklı ve daha iyi bir uyarlama yapılır. İsimler Türkçe ve özgün olur, mekaniklere yenilikler eklenir.
- **GitHub:** merge, push, referans dosyaları ve master plan dokümanı gönderilir.
- **PvP:** hiç yok. Azphel PvP ağacı, turnuva ve arena kapsam dışı.

---

## FAZ 0 — GitHub'a gönderim (ilk iş)
1. `git checkout main && git merge --no-ff fix/phase-a-critical`. İki branch arasında çakışma beklenmiyor.
2. `docs/reference/` altına şunları ekle (repo private olduğu için uygun):
   - `Jinteia_Guides_RPTRX.pdf` (7,6 MB)
   - `REHBER_DATA_YEDEK.md`
   - `index_YEDEK.html`
   - `nihor2_site_dump.md`: bu oturumda çıkarılan amblem, rün, aura, spirit, companion ve ağaç verilerinin ham hali
3. Kökteki `REHBER_DATA_YEDEK.md` ve `index_YEDEK.html` kopyalarını `docs/reference/` altına taşı (`git mv`).
4. Bu planı `docs/MASTER_PLAN.md` olarak yaz. Eski `m2dev_master_hybrid_blueprint.md` dosyasının başına "yerine geçti" notu ekle.
5. Commit at ve `git push origin main` yap. `fix/phase-a-critical` branch'ini de push et (geçmiş için).
6. PDF için Git LFS gerekmez (8 MB). `Metin2.exe`'nin LFS'e alınması Faz 1'de yapılacak.

---

## OYUN VİZYONU
- **8 Ekim video tasarım güncellemesi:** hedef ağı, Build Atölyesi, Zanaat Rotası, Rota Sözleşmeleri, Yoldaş Merkezi, Görünüm Arşivi ve Yolculuk Panosu [video analizinde](design/NIHOR_VIDEO_ANALYSIS.md) tanımlıdır. Önceki rakip sayı/isim listeleri referanstır; yeni uygulama hedefi değildir. Kozmetik güç vermez, pet node sayısı kopyalanmaz, kör otomatik kehanet roll yerine kalıcı iki teklif kullanılır. Fazlarda [DESIGN-01 kabul kriterleri](tasks/design-01-nihor-video-modernization.md) uygulanır; nihai protokol/ekonomi kararları kritik review bekler.
- **8 Ekim özgünlük sözleşmesi:** Nihor referansı kopyalanacak uygulama değildir.
  Kızıl Tempo/Rüzgâr Çemberi/Sismik Yankı/Diken Nöbeti, oyuncunun kaynak tüketimi
  ve zamanlama seçimini değiştirir; yazıtlar kalıcı teklif ve açık bedeller sunar.
  Gerçek kaynak sınırı, davranışlar ve faz kabulü
  [farklılaşma sözleşmesinde](DESIGN_DIFFERENTIATION.md) ayrıntılıdır. Bu tasarım
  henüz çalışan sistem veya ölçülmüş üstünlük sayılmaz.
- **7 Ekim hedef netleştirmesi:** Nihor × Celestial × Origins güçlü yanlarının özgün,
  modern ve kullanışlı bir PvE özel sunucuda birleşimi; büyük global oyuncu kitlesi
  hedeflenir. Oyuncular arası savaş eklenmez. Kaynakların gerçek entegrasyon durumu
  ve global kabul kapıları [kaynak audit'inde](SOURCE_AND_GLOBAL_AUDIT.md), çalışan
  yerel teslim sırası [yerel uygulama planında](LIVE_IMPLEMENTATION_PLAN.md).
- **Tür:** PvE, farm ve build odaklı ARPG-Metin2.
- **1-300 seviye:** 60-90 dakikada biter (Nihor'daki gibi). Bu aşamada düz vuruş ve canavar efsunu yeterli.
- **300 sonrası asıl oyun:** Paragon 0→1000, Yıldız Haritası, amblem build'leri, Portal kademeleri, zindan merdiveni, gear merdiveni ve ekonomi.
- **Tasarım ilkesi:** her güç sisteminin bir tavanı ve bir seçimi var. Celestial'deki sonsuz grind yok. Nihor'un en güçlü yanı olan "skill'i dönüştüren amblem" fikri, bizde daha derin ve daha adil olacak.

### Ana döngü
Haritada metin ve canavar kes → shard, materyal, bilet ve yang topla → Pazar Aynası'nda sat ve gear/amblem al → zindan ve portal kademesi zorla → daha iyi drop → Paragon / Yıldız / amblem gelişimi.

---

## SİSTEM KATALOĞU
Her başlık şu sırayla anlatılıyor: Tasarım → Nihor'dan farkımız → Teknik.

### 1. Seviye 1-300 ve harita rotası
- **Rota:** 1-30 2. köy → 30-50 Örümcek Zindanı 1 → 50-75 Örümcek Zindanı 2 → 75-100 Sürgün Mağarası 1 → 100-120 Sürgün Mağarası 2 → 120-150 Eskişehir → 150-200 Nefrit Körfezi → 200-250 Gautama Uçurumu → 250-300 Yıldırım Dağları.
- **Başlangıç sandığı (Lv1 Chest):**
  - +9 set
  - 200 efsun nesnesi ve 200 arttırma kağıdı
  - Tecrübe Yüzüğü ve Vio İksiri
  - Perma Boni Adder (5 efsun ekler)
  - Companion's Reading (otomatik toplama)
- **6-7. efsun kuralı:** 300'e kadar Ortalama + Canavar. 300 sonrasında Metin + Canavar, ya da Beceri + Canavar.
- **300'e kadar gear geliştirilemez.** Güç yalnızca seviyeden ve efsundan gelir. Lv55 zırh ve kalkan NPC'den 1.000 yang'a alınır.
- **Teknik:**
  - Level 300 altyapısı hazır. Faz D işlerini tamamla: mob seviyesini `uint16` yap, `PERCENT_LVDELTA` değerini kısıtla, stat puanı kuralını düzelt.
  - `exp_table` 1-300'ü 60-90 dakikaya göre yeniden kalibre et. Bunu `tools/exp_curve.py` ile simüle et.
  - Haritalar: mevcut 68 haritaya eksikler eklenir (Nefrit Körfezi, Gautama, Yıldırım Dağları: `metin2_map_n_*`). Spawn ve `mob_proto` 150-300 seviye mobları için düzenlenir.
  - F5 Işınlanma Yüzüğü:
    - Sekmeler: Şehirler / Seviye Haritaları / Farm / Zindan Lobisi / Özel
    - Hotkey atama
    - Quest + Python ile yapılır. Mevcut `uidungeoninfo.py` ışınlanma kodu yeniden kullanılır.

### 2. Paragon (YENİ, 300 sonrası tek exp barı)
- **Tasarım:**
  - Lv300'den sonra tüm exp **Paragon 0→1000** barına akar.
  - Her Paragon seviyesi **+2 Saldırı Değeri** ve **4 sayfaya 1'er puan** verir.
  - **4 sayfa ve 16 stat:**
    1. Temel: STR / INT / DEX / VIT
    2. Saldırı: Kritik / Saldırı Değeri / Büyü Hızı / Delici
    3. Savunma: Canavar Savunması / Zırh / Max HP / HP Yenilenme
    4. Özel: EXP / Drop / Yang / Hareket Hızı
  - Her statın tavanı var (örnek: Canavar Savunması en fazla 1000 puan).
  - **Build profilleri:** 3 slot kaydet/yükle. İlk 3 sıfırlama ücretsiz, sonrası "Paragon Mühürü" ile.
- **İçerik kapıları (Nihor'dan uyarlanmış):**

  | Paragon | Açılan içerik |
  |---|---|
  | P25 | Kemer |
  | P50 | P50 silah ve zırh, Yakut takı seti |
  | P150 | Dünya Ödül Sandığı (World Bounty), P150+ ekipman |
  | P250 | Pet Artefaktları ve Pet Ekipmanı |
  | P350 | Büyük Portal, Taliko'ya karşılık gelen zindan |
  | P500 | Mistik Portal, Zodyak Çölü haritası |
  | P650 | Elit Portal, Maymun Tanrı zindanı |
  | P1000 | Kahraman zindanları ve Takım Seferi (Platun karşılığı) |

- **Nihor'dan farkımız:**
  - Tavan 1000 (Nihor'da 2000). Prestige yok.
  - P1000'e ulaşıldığında exp, "Yıldız Tozu" ve kozmetik ödüllere dönüşür.
- **Teknik:**
  - Mevcut `mastery_level` / `mastery_exp` alanları **Paragon** olarak yeniden adlandırılır (migration 007).
    - `TPlayerTable` içine `paragon_points[16]` (uint16) ve `paragon_builds[3][16]` eklenir.
    - Kayıt `starmap` blob'u gibi VARBINARY ile yapılır. Uzunluk kontrolü Faz A'da eklenen kalıpla yapılır.
  - `StarMap_GainExp` fonksiyonu `Paragon_GainExp` olur. Exp eğrisi 1000 seviyeye ve 2 milyarın altına kalibre edilir.
  - Bonuslar `ComputePoints` içinde uygulanır. Bunun için `CStarMapManager::ApplyBonuses` kalıbının aynısı `CParagonManager` olarak yazılır.
  - Paket: `CG::PARAGON` (puan ver, sıfırla, build kaydet/yükle), `GC::PARAGON`.
  - UI: `uiparagon.py`'ın 16 statlık iskeleti zaten var. `cw_player` stub'ı gerçek pakete bağlanır.

### 3. Yıldız Haritası (mevcut, Paragon'a bağlanır)
- **Yıldız puanı kaynağı:**
  - Her 6 Paragon seviyesinde 1 puan (P1000'de 166 puan).
  - Ayrıca "Takımyıldız Taşı" ile en fazla +10 puan. Bu taş Kahraman zindanı ilk geçişlerinde düşer.
- **4 takımyıldız** (PvP yok, Azphel karşılığı eklenmez):
  - Kılıç
  - Kalkan
  - Avcı (canavar, metin, boss)
  - Talih (yang, drop, exp)
- **Ekler:**
  - APPLY tavanları `starmap.txt` içindeki `Caps` grubuyla tanımlanır (Faz E).
  - Keystone dışlamaları config'e taşınır.
  - Nihor'daki Daevanion fikrinden **Mitik düğümler** alınır: belirli bir becerinin seviyesi +1 (Rün sistemindeki "Skill level +10" ile birlikte çalışır).
- **Teknik:**
  - `starmap.txt` formatına `SkillLevel`, `Exclusive` ve `Caps` alanları eklenir.
  - `CStarMapManager::GetTotalPointsEarned` artık Paragon seviyesini okur.

### 4. Amblem Sistemi ("Mühür" sistemi, ana farklılaşma)
**7 Ekim özgünleştirme kararı:** [Kadim Mühürler v2 yönü](design/emblem/SYSTEM_V2.md)
uygulanır: altı sınıf slotunda tek aktif çekirdek, benzersiz mühür, farklı ekol
rolleri ve 3+3 karışık build. Altılı rezonans üçlünün üst sürümüdür; bağımsız
çarpan gibi iki kez eklenmez. Veri/build kural çekirdeği önden hazırlanabilir;
canlı item/combat/CG-GC entegrasyonu FAZ 3–4 bağımlılıklarını bekler.
**Nihor'da:** her alt sınıfa 2 set × 6 = 12 amblem düşer, toplam 96. Her amblemin sabit, değiştirilemez roll'ları var ve sandıktan rastgele çıkar.

**Bizim uyarlamamız ("Kadim Mühürler"):**
- **96 mühür.** 8 alt sınıf × 2 ekol × 6. Her ekolün bir **Çekirdek** mühürü (becerinin davranışını dönüştürür) ve 5 **Destek** mühürü var. Mekanik arketipler Nihor'la aynı aileden; isimler, değerler ve ek mekanikler bizim.

  | Alt sınıf | Ekol A | Ekol B |
  |---|---|---|
  | Bedensel Savaşçı | Kızıl Tempo: yük kur ve bitirişi seç | Rüzgâr Çemberi: alan baskısı / SP ve ısı |
  | Zihinsel Savaşçı | Sismik Yankı: işaretli zeminde artçı darbe | Diken Nöbeti: PvE karşılık yükünü beceriyle harca |
  | Bıçakçı | Zehir Dartı ve patlama | Flicker şarjları |
  | Okçu | Ateşli Ok zinciri | Ok Yağmuru fırtınası |
  | Silahlı Sura | Ejderha Hortumu | Karanlık Lanet |
  | Büyülü Sura | Alev Ruhu | Kara Alev Aurası |
  | Ejderha Şaman | Totem / Yanık | Meteor Yağmuru |
  | İyileştirme Şaman | Gök Gürültüsü Ruhu | Pençe Kaskadı |

- **Özgünlük ve kalite hedefleri (oyun ölçümüyle kabul edilir):**
  1. **Ekol Rezonansı:** aynı ekolden 3 mühür takılınca küçük bonus, 6 mühür takılınca büyük bonus (referans arşivinde doğrulanmamış sistem yokluğu kesin iddia edilmez). Karışık 3|3 ve 4|2 build'ler de bu sayede ödüllendirilir.
  2. **Roll İnceltme:** Nihor'da roll'lar değişmez. Bizde "Mühür Özü" ile tek bir roll satırı yeniden atılabilir. Diğer satırlar kilitli kalır, maliyet her denemede artar. Böylece kötü roll'lu bir amblem çöp olmaz.
  3. **Mühür Seviyesi +0→+5:** Aynı mühürden ikinci bir kopya beslenerek roll aralığının tavanı %5'er yükselir. Kopya amblemler bu yolla değer kazanır.
  4. **Açık ve sınırlı stat ölçekleme:** kaynak statı, menzil/tick/zincir tavanı ve bedel M2DEV config'inde tanımlanır; referans katsayıları aynen taşınmaz. Shift tooltip formülü ve sınırı gösterir; sonuç gerçek combat/simülasyonla ölçülür.
  5. **Build Ön İzleme:** Oyun içi wiki'de "Mühür Simülatörü". Nihor'daki Chest Gamble benzeri bir sandık simülasyonu ve oran tablosu da olur.
  6. **Her ekol için kullanım alanı:** tek hedef, alan, dayanıklılık ve kaynak etkinliği aynı gear ile ölçülür. Hiçbir ekol giriş şartı veya bütün içeriklerde zorunlu en iyi seçim olmaz. Nihor'daki oynanma oranı arşivden çıkarılamaz; üstünlük oyuncu testiyle doğrulanır.
- **Kaynak:**
  - Mühür Sandığı: zanaat (F10), Mavi Ölüm ve Baykuş zindanı sandıkları, Ödül Sandıkları.
  - Sandıktan 96 mühürden biri rastgele çıkar. "Ekol Sandığı" ile kendi ekolünü hedeflemek mümkün, ama daha pahalı.
- **Teknik:**
  - **Mevcut altyapı yeniden kullanılır.** `alternative_arts.cpp/h` zaten Flicker, Cyclone, Earthshaker, Void Blade, Abyssal Nova, Solar Flare, Chain Lightning ve Master of Chains davranışlarını hook'luyor:
    - `OnSkillUse` (`char_skill.cpp:2477`)
    - `OnAttackHit` (`char_battle.cpp:1707`)
    - `OnHeartbeatPulse` (`main.cpp:270`)
  - Bu modül veri güdümlü bir **`CEmblemManager`** motoruna dönüştürülür:
    - `share/locale/english/emblem_proto.txt` her mühürü tanımlar: id, sınıf, ekol, çekirdek mi, roll satırları (min/max/tip), stat ölçekleme ve davranış kodu.
    - Davranış kodları C++ handler'lara eşlenir, toplam yaklaşık 40 handler: `CYCLONE_TOGGLE`, `CHAIN_BOUNCE`, `TOTEM_SUMMON` vb.
  - **Item:** yeni `ITEM_EMBLEM` tipi.
    - Roll değerleri soketlerde saklanır: `alSockets[3]` + attr'ler. Her roll satırı bir attr çifti olur (`ITEM_ATTRIBUTE_MAX_NUM` = 7 satıra yeter).
    - Mühür seviyesi ve rezonans flag'i `socket2`'de durur.
  - **Ekipman penceresi:** yeni envanter penceresi `EMBLEM_INVENTORY`. 6 sınıf slotu + 4 aura + 4 ruh + 1 yoldaş = 15 slot.
    - Dragon Soul envanter kalıbı (`DRAGON_SOUL_INVENTORY`) örnek alınır.
    - `TItemPos` window tipi eklenir. Equip, unequip ve DB kaydı `item` tablosunda `window` değeriyle yapılır.
  - **Performans:**
    - Pulse taraması saniyede 2 kez tüm oyuncuları dolaşmak yerine sadece aktif mühürü olanları gezer. Bunun için `CEmblemManager` içinde bir set tutulur.
    - Efektler istemcide `InstanceBaseEffect.cpp` (mevcut) ile çizilir.
  - **Client:** `uiEmblem.py` mevcut (518 satır, şimdilik GM test komutları). Gerçek pencereye dönüştürülür: slotlar, tooltip'ler, rezonans göstergesi.
  - **Denge aracı:** `tools/emblem_sim.py` DPS simülasyonu yapar. Hedef değerler PDF'deki sınıf puan tablosundan (temizleme, tek hedef, metin, hız) alınır.

### 5. Göksel Rünler (beceri pasifleri)
**7 Ekim özgünleştirme kararı:** v2 yönündeki Güç/Ritim/Alan/Odak aileleri ve
sunucunun atomik, relog ile yeniden atılamayan iki seçenekli yazıt teklifi FAZ 6'da
uygulanır. Dört yuva, aynı pasifin tekrarlanmaması, Yazıt Kalemi ve efektif seviye
tavanı korunur. Aileler zorunlu birer yuva değildir.
- **Nihor'da:** her beceriye "Celestial Rune: <beceri>" basılır. Her rün rastgele bir pasif verir ve her pasif o beceride yalnızca bir kez olabilir.
  - Pasif havuzu: CD -10%, Mana -15%, Hasar +8%, Skill Lv +10, +1 vuruş, Skill Speed +200, Şarj +2, Kan Bedeli (+15%), Alan +50%, Menzil +250/300/400, Etki +25% (buff becerileri için).
  - Ek olarak 8 adet "Mastery" (bütün beceriler +10 seviye) ve 10 adet "Focus" (yanık, lanet ve zehir yığınlarına +1).
- **Uyarlama ("Göksel Yazıt"):**
  - Her beceride en fazla **4 yazıt yuvası** olur. Yuvalar Yıldız Haritası'ndaki mitik düğümlerle açılır.
  - Hedefleme Nihor'dan iyi: **Yazıt Kalemi** ile istenmeyen pasif silinip yeniden basılabilir.
  - **Focus rünleri** doğrudan ekol mühürleriyle eşleşir. Örnek: Kara Lanet Odağı, Karanlık Lanet ekolünün yığınına +1 ekler. Böylece rün sistemi amblem sistemine bağlanır.
  - Sınıf Mastery'leri P750 sonrası Kahraman zindanı drop'udur.
- **Teknik:**
  - Beceri başına rün durumu yeni bir `player_skill_rune` tablosunda tutulur: `pid`, `skill_vnum`, `slot`, `passive_id`. Yükleme `TPlayerTable`'a değil, ayrı bir GD/DG paketiyle yapılır.
  - Etkiler `CHARACTER::ComputeSkill` ve becerinin hasar formülünde uygulanır (`char_skill.cpp`): CD, mana, hasar, vuruş sayısı, alan, menzil.
  - Skill seviyesinin 40'ın üstüne çıkması (Skill Lv +10) `SKILL_MAX_LEVEL` sınırını etkiler. Gösterim için "efektif seviye" ayrı hesaplanır; `skill_proto` formülleri 50 seviyeye kadar genişletilir.

### 6. Aura Mühürleri
- **2 sandık tipi:** normal ve Mistik.
- **Normal havuz (Nihor'daki 10'dan uyarlama):**
  - Yetenek Ustası (Beceri Hasarı +%1-98, mana +%30)
  - Barbarlık Ustası (Ortalama +%1-84, vuruş başına %5 HP)
  - Akıl > Madde (+HP/SP)
  - Ejderha Kutsaması (Kritik + Normal Hasar Direnci)
  - Doğa Kutsaması (Saldırı Değeri + Hareket Hızı)
  - Çürüme Mührü (düşman yenilenmesini engeller)
  - Cesaret Nişanı (Pelerin menzili)
  - Eterik Akış (mana -%)
  - Ezici Darbe (sersemletme)
- **Mistik havuz (15):**
  - Mana İllüzyonu, Tam Can Uzmanı, Güçlü Kalkan, Hayalet Yürüyüş, Demir Deri
  - İnfazcı, Kana Susamışlık, Son Direniş, Arkan Aşırı Yük, Amansız
  - Vahşi Aşırı Yük, Kıyım, Yük Hayvanı, Sürü Kırıcı, Direnç Kırıcı (12 direnç tipinden biri)
- **Uyarlama:** 4 aura yuvası olur. Mistik auralar en fazla 2 tane takılabilir.
- **Teknik:** Mühür motorunun "pasif stat" ve "koşullu çarpan" handler'ları kullanılır: tam HP, düşük HP, yakındaki mob sayısı, öldürme sonrası buff.

### 7. Ruh Mühürleri (Spirit)
- **24 tip, 5 toz rengi:** Sarı, Yeşil, Beyaz, Mor, Elemental.
- **Örnek değerler (normal → Efsanevi):**
  - Kritik Hasar %2 → %20
  - Saldırı Değeri 30 → 300
  - Beceri Hasarı %5 → %20
  - Canavar %5 → %20
  - Evrensellik 5 → 15
- **4 yuva.**
- **Yükseltme:** +0 → Efsanevi, "Elemental Toz" ile yapılır.
- **Uyarlama:** Efsanevi bir mühür "Saflaştırma" ile başka bir ruh tipine dönüştürülebilir (toz iadesi %50). Böylece yanlış tipte efsanevi çıkınca emek boşa gitmez.

### 8. Yoldaş Mühürleri ve Pet Sistemi
- **Yoldaş mühürleri** (Lv35 / 50 / 65 açılır):
  - Pet statları +%75
  - Binek ekipmanı +%50
  - Pet exp ×2
- **Pet:**
  - Seviye 1 → 500. Pet Serumu ile tavan 100 → 500'e çıkar.
  - Her pet Lv1'de Canavar +%20 ile başlar. Lv500'de bu değer yaklaşık +%240 olur.
  - Seviye başına 1 stat puanı. Verilebilecek statlar: Delici +0.5, Kritik +0.5, Zehir/Lanet/Büyü/Yanık/Yıldırım +0.15, Diken +25, Beceri/Ortalama +0.2.
  - **Pet bonusları:** en fazla 3 tane, iç roll'lu. Pet Bonus Ekleyici, Maymun Tanrı zindanından düşer.
  - **Pet Artefaktları:** yaklaşık 12 tür, sadece portal drop'u. Her türden yalnızca biri takılabilir.
  - **Yuvalar:** başta 3, Bel Çantası (Elit Portal Süper-Elit drop'u) ile 5'e çıkar.
  - **Otomatik toplama:** Yoldaş Okuması.
- **Pet Mastery referansı** (arşivde 66 düğüm; bu sayı uygulama hedefi değildir). M2DEV rol/bedel yolları ve node sayısı özgün prototip/ölçümle belirlenir; aşağıdaki liste kaynak karşılaştırmasıdır:
  - Bağlar: Soul Link, Vitality/Dex/Int/Str, Ultimate, Divine
  - Element dalları: Ateş, Yıldırım, Zehir, Lanet, Büyü
  - Kritik dalı: Deadly Precision → Ruthless → Predator's Eye, Killing Instinct (%75 kritik hasar)
  - Savunma: Iron Shell, Guardian
  - Keystone'lar: Ghostwalk, Titan's Resilience, Bloodfury, Soul Harvest, Thornmail
- **Uyarlama:**
  - Ağaç bizim 5 element temamıza göre yeniden çizilir, isimler Türkçe olur.
  - Puan kaynağı: pet seviyesi ve "Ustalık Rozeti".
  - **Sefer Ustalığı düğümü** Sefer sisteminin slotunu açar.
- **Teknik:**
  - Mevcut `__PET_SYSTEM__` (`petsystem.cpp`) temel alınır. Yeni `pet_data` tablosu: `pid`, `pet_vnum`, `level`, `exp`, `stats[10]`, `bonus[3]`, `mastery_blob`.
  - Artefaktlar `ITEM_PET_ARTIFACT` tipiyle pet ekipman penceresine takılır (envanter yanı 5. buton).
  - Bonuslar sahibe `ComputePoints` sırasında uygulanır. Yoldaş mühürü çarpanı bu aşamada eklenir.

### 9. Portallar (endgame motoru)
- **Döngü:**
  - Portal açılınca rastgele harita ve rastgele mob seti gelir. %100'e ulaşınca boss çıkar.
  - %100 yaklaşık 2.000 mob demek. Her metin %10 sayılır.
  - Her geçişte **Kademe** artar: mob gücü ve drop artar.
- **Portal tipleri:**
  - **Büyük Portal** (P350): +1 kademe.
  - **Mistik Portal** (P500): +N kademe.
  - **Elit Portal** (P650):
    - 25 elit (sarı) mob şartı var.
    - İlk haritada düşük şansla Süper-Elit (kırmızı) çıkar ve Bel Çantası düşürür. Bu şans kademeden bağımsızdır.
    - "Büyülü Küre" Süper-Elit'in çıkıp çıkmadığını gösterir. Portal Kırığı ile yapılır.
- **İnfüzyonlar:** EXP+, Drop+, Çift Boss Drop, Boss Drop+, Kırık Drop+, Kademe Kilidi. Üst üste eklenebilir.
- **Droplar:**
  - Yeşil ve Mavi Gem (Ortalama %150 / Beceri %75)
  - Lapis (Kehanet için)
  - 8. efsun ekleyici ve değiştirici
  - Divine Küre
  - Egzotik ekipman ve taş
  - Pet artefaktı
  - Paragon Parşömeni
- **Uyarlama ("Kadim Geçitler"):**
  - **Geçit Modifikatörleri:** her portal 1-3 rastgele modifikatörle açılır (örnek: "moblar %20 hızlı", "boss iki kez"). Modifikatör zorluğu arttırır, drop da onunla birlikte artar. Celestial'in portal modifikatör fikri buradan geliyor; PoE'deki harita mod sistemine benzer.
  - **Haftalık Sezon Ligi yok** (PvP olmadığı için). Bunun yerine kişisel kademe rekoru ve sıralama tablosu tutulur (PvE).
- **Teknik:**
  - Yeni `game/portal.{h,cpp}`. Mevcut `dungeon.cpp` instance altyapısı kullanılır (`CDungeonManager::Create(mapIndex)`).
  - Harita havuzu: mevcut 118 harita klasöründen seçilecek yaklaşık 15 harita. Mob havuzu: kademe ölçeklemeli `mob_proto` grupları.
  - Kademe ölçeklemesi spawn sırasında HP, hasar ve direnç çarpanı olarak uygulanır: `CHARACTER::SetPoint` ile mob özel çarpanı. `TMobTable` değişmez.
  - **Kritik teknik gereksinim:** Nihor'da kahraman boss HP'si 30 milyara kadar çıkıyor. HP ve hasar şu an `int32`.
    - **Seçenek A (önerilen):** Mob HP ölçeklemesi "yüzde HP" ile yapılır. HP ≤ 2 milyar tutulur ve direnç ile hasar azaltma çarpanı uygulanır. Böylece HP `int32` kalabilir.
    - **Seçenek B:** HP ve hasar `int64` yapılır. Bu çok büyük bir refactor: `points[]` long, paketler, istemci ve 14 haneli hasar. İstemcideki `ENABLE_FOURTEEN_DIGIT_DAMAGE` sadece gösterim.
    - Plan Seçenek A'yı kullanır. Hasar sayıları istemcide "k / kk / kkk" kısaltmasıyla gösterilir.
  - Portal kademesi ve infüzyon durumu quest flag'lerinde (`portal.<tip>.tier`) tutulur.

### 10. Kehanetler — Rota Sözleşmeleri
- Oyuncu içerik/ödül hedefini seçer; sunucunun kalıcı iki teklifinden birini alır.
  Teklif maliyeti, koşulu, varsa bedeli ve ödülü seçimden önce görünür.
- Relog, timeout ve tekrarlı paket aynı teklifi döndürür; ücretsiz yeni RNG veya
  kör otomatik roll yok. İptal, süre bitimi ve ilerleme/ödül tüketimi ayrı tanımlanır.
- Ödül türleri kaynak yönlendirme, craft ilerlemesi veya sınırlı içerik ödülü
  olabilir; rakibin garanti item/efsun değerleri doğrudan kullanılmaz. Ekonomik
  tavanlar FAZ 8 ve 12 simülasyonu ile belirlenir; bu liste henüz denge config'i değildir.
- Teknik: ENABLE flag + CG/GC; offer/operation/config kimlikleri DB'de kalıcıdır.
  Boss/refine/sandık hook'u ödülü atomik olarak bir kez tüketir/verir; DB satır
  sonucu doğrulanır, ana thread ağır SQL beklemez. Migration kendi fazındadır.
- [Video farkları ve kabul](tasks/design-01-nihor-video-modernization.md#route-02--contract-08--journey-09--hedefe-yönelik-içerik).

### 11. Efsun Katmanları ve Zanaat Küreleri
- **Efsun slot yapısı:**
  - 1-5: normal efsunlar (switch ve Perma Adder)
  - 6-7: Greater küreler
  - 8: Portal Ekleyici ve Değiştirici. Örnek değerler: %3 Işık Hızı, %5 Metin, %5 Beceri, 5 Evrensellik.
  - 9: Kadim Sözler
- **Küreler:** Annulment (sil), Exalted (ekle), Chaos (yeniden at), Divine (kademe yükselt T5 → T10 → İlahi). Her birinin Greater versiyonu 6-7. slotlar için.
- **Exalted havuzu:** Portal Hasarı, Büyü Gücü, Boss, Kritik Şansı, Kritik Hasar, Yanık, Lanet, Direnç Yoksayma (sadece 1-5. slotlar).
- **Uyarlama:**
  - **Kilit küresi:** Chaos atılırken 1 satır kilitlenebilir. Bu, Nihor'daki saf RNG'yi yumuşatır.
  - İlahi kademe görsel olarak altın renkte gösterilir.
- **Teknik:**
  - 7 normal attr slotu var (`ITEM_ATTRIBUTE_MAX_NUM = 7`). 8. ve 9. slot için `ITEM_ATTRIBUTE_MAX_NUM` 9'a çıkarılır. Bu değişiklik `item` tablosuna, `TPlayerItem`'a, paketlere, istemciye ve offline shop'a dokunur. Ayrı ve dikkatli bir migration gerekir (008).
  - Tier değeri attr değerinin içine kodlanır, ya da `attr_tier` sütunu eklenir.
  - Kürelerin kullanımı mevcut `USE_CHANGE_ATTRIBUTE` akışının (`char_item.cpp` ~4538) genişletilmesiyle yapılır. Switchbot için planlanan `TryChangeAttribute` refactor'ü burada ortak kullanılır.
  - `item_attr.txt` exalted havuzu ve tier tabloları için genişletilir: `item_attr_exalted.txt`.

### 12. Tılsımlar
- 6 tılsım + 1 Çekirdek:
  - Yıldırım (+Beceri)
  - Ateş (+Ortalama)
  - Rüzgar (+Canavar)
  - Buz (+Metin)
  - Karanlık (+Kritik Hasar)
  - Toprak (+Boss)
- **+200'de değerler:** element %100, ikincil bonus %50 (Rüzgar'da %100, Karanlık'ta %30).
- +0'dan +200'e çıkmak için 20.100 Ruh Taşı ve shard gerekir. Her 50 seviyede bir **SR** atlanır ve maliyet o noktada sıçrar.
- **Çekirdek:** 6 tılsımın hepsi takılıysa çalışır. Bonusu tüm tılsımların SR seviyesine göre ölçeklenir.
- **Uyarlama:** element mob ikonu HP barında gösterilir. Nihor'da tılsımlar portalda çalışmıyor; bizde portallar da elementli olur.
- **Teknik:**
  - `ITEM_TALISMAN` tipi ve 7 slotlu pencere.
  - Mob elementi `mob_proto`'ya yeni bir `element` sütunu olarak eklenir. Bu `TMobTable` değişikliği Faz D'deki uint16 seviye işiyle birlikte yapılır.

### 13. Ruh Taşları (Spirit Stones)
- **Saldırı taşları:** Canavar, Ölümcül Darbe, Delici, Diriliş.
- **Savunma taşları:** Kaçınma, Sıyrılma, Hız, Mana/Can Çalma, Canlılık. Ayrıca Kritik, Blok, Büyü Hızı ve Bekleme Süresi taşları.
- +12'ye kadar yükseltilir, sonra Egzotik versiyonu var.
- Envanter III sekmesinde ayrı bir pencerede takılır. Söküp takma %100 başarılı.
- **Teknik:** mevcut Dragon Soul (Simya) sistemi bu işe uyarlanabilir. `DSManager` ve `DRAGON_SOUL_INVENTORY` hazır. **Öneri:** Dragon Soul altyapısı "Ruh Taşı" olarak yeniden tematize edilir; yeni bir sistem yazılmaz.

### 14. Beceri Güçlendirici ve Kutsama Yüzüğü
- **Beceri Güçlendirici** (beceri başına bir item):
  - Kademeler: M1-M5 → G1-G7 → P.
  - Üretildiğinde hasarı yaklaşık 2 katına çıkarır. Üst kademeler bekleme süresini azaltır.
  - Örnek: G-1'de Ateşli Ok'a +%28 kritik hasar.
  - Teknik: `ITEM_SKILL_BOOSTER` (vnum başına bir beceri). Etkiler `ComputeSkill` içinde uygulanır.
- **Kutsama Yüzüğü:**
  - %10'dan %100'e kadar yükseltilir. Her %10 adımı +10/20 Beceri Hasarı verir. Sonrası Egzotik.
  - "Demirci Becerisi" bonus itemi takılır: beceri hasarı, Saldırı Değeri, Kritik, Canavar, Evrensellik, statlar ve Metin/Boss.

### 15. Gear Merdiveni
1. Lv75 silah ve Lv80 "Ruh Kristali" seti (+0'dan +9'a, 4 takı yuvası)
2. P25 Kemer ve P50 Kemer (2, 4 ya da 7 bonus)
3. P50 silah ve zırh
4. Yakut, sonra Sitrin takı setleri (+0, +2, +6)
5. Kyanit zırh, sonra Magma zırh
6. Rün Kılıcı ve Ejderha Ateşi silahı
7. Omuz Kuşağı (7 bonus)
8. İlahi Kalkan ve İlahi Kemer
9. Silah Kalitesi %5-20

- Silah ve zırhın temel rollü: Beceri %27 ya da Ortalama %60. Yeşil Gem ile en fazla 140 Ortalama / -30 Beceri yapılabilir.
- **Kaynak:** Celestial'den alınmış mevcut itemler kullanılır. `tools/import_celestial_items.py` ile 5., 6. ve 7. zırhlar ve Zin silahları zaten eklenmiş. Eksik tier'lar için yeni vnum aralığı ayrılır: **90000-99999**.

### 16. Sarf Malzemeleri (kalıcı)
- Mavi, Sarı, Kırmızı, Beyaz, Turuncu ve Yeşil Çiy. Kademeler: +9 → "+" → "++".
- Mor İksir (hareket hızı), Altın Madalya / Para (Yang Faktörü), Hırsız Eldiveni (drop), Yeşil İksir, Hız Çiyi, EXP Çiyi.
- Hepsi kalıcı (permanent) item. Bunlar mevcut `affect` sisteminde süresiz affect olarak uygulanır.

### 17. Zindan ve Harita Merdiveni
| İçerik | Kapı | Not |
|---|---|---|
| Razador / Nemere / Jotun / Mavi Ölüm | 300 | Düşük zindanlar, amblem sandığı |
| Natuhu (Baykuş) | 300 | Amblem ve materyal |
| Farm haritaları 1-2 (Çöl / Wüste) | 300 | Shard, Enerji Kırığı, Ruh Taşı, anahtar, pity item |
| Koloni 1-2 (Jinno) | P150 | Ödül görevleri |
| Taliko karşılığı | P350 | Kuşak Ekleyici. %70 blok gerekir; oyuncu ölürse boss yenilenir |
| Zodyak Çölü | P500 | Taliko bileti, Kuşak Değiştirici |
| Maymun Vadisi | P500 | Kemer Değiştirici, Maymun Tanrı bileti |
| Maymun Tanrı zindanı | P650 | Kemer ve Pet Bonus Ekleyici |
| Kuzey Rüzgarı / Mağara 3 | P1000 | Yang |
| Kahraman Razador / Nemere / Jotun | P1000 | Mühür ve küreler. %65 direnç |
| Takım Seferi (Platun karşılığı) | P1000 | Chaos küresi ve Mühür |
| Nalantir karşılığı | P1500 → bizde P1000+ | Uç içerik |

- **Teknik:**
  - Zindanlar mevcut `dungeon` + quest altyapısıyla yazılır.
  - Zindan Bilgi penceresi (`dungeon_info.cpp`) bu listeye göre güncellenir.
  - "Zindan katları arası ışınlanma gecikmesi yok" seçeneği eklenir.
  - Battle pass'teki `BP_MISSION_DUNGEON` tetikleyicisi buraya bağlanır (Faz C).

### 18. Ödül Sandıkları (Bounty)
- **Türler:** Dünya, Zindan, Portal ve Kahraman sandıkları.
  - Aynı anda yalnızca 1 sandık aktif olabilir. İptal edilemez, sadece yok edilebilir.
  - Hedef listeleri harita ve zindan bazında PDF'den alındı.
- **Ödül havuzu:** Gerçeğin Kitabı, Mühür ve Aura sandıkları, pity itemleri. Kahraman sandığında Mistik Aura sandığı çıkar.
- **Teknik:** quest tabanlı. "Görev sandığı" item'ı açılınca quest başlar. Kesim sayaçları için battle pass'teki `TriggerProgress` hook'ları yeniden kullanılır.

### 19. Sefer Sistemi (Expedition)
- **Yerleşimciler:** Common ve Uncommon tier'ları var. Rare ve üstü bizim tasarımımız olacak.
- **Perkler:** Hızlı, Güçlü, Şanslı, Gölge, Bilge, İlahi, Anka.
- **Görev süreleri:** 1, 3, 6, 12 ve 24 saat; kolay ve zor. Bir sonraki süreye geçme eşiği %60 başarı.
- **Ödüller:** Taskal, Kemer Ekleyici, Divine Küre, Adanos Taşı.
- **Teknik:**
  - Yeni `expedition` tabloları: settler ve mission.
  - Zamanlayıcı çevrimdışıyken de çalışır. Sonuç girişte ve pencere açıldığında hesaplanır (`start_time + duration`).
  - Pencere Python ile, sonuçlar `GC::EXPEDITION` paketiyle gelir.

### 20. Sigiller
- Seviye atlatılabilen, tier kırılabilen ve değiştirilebilen ekipman. Takım Seferi ve uç zindan drop'u.
- Bonus havuzu: Büyü Gücü, Kritik Hasar, Ortalama, Beceri, Canavar, Metin.
- Endgame'in son halkası.

### 21. Ekonomi
- **Yang Faktörü:** nihai çarpan. Faktör 2 = %20.
- **Çift Yang:** %100 stat ile %10 şans. Tavan %1000 statta yaklaşık %99,6.
- **Yüksek zindanlar yang düşürmez.** Yang kaynakları portal, seviye haritaları ve farm haritaları.
- **Drop Şansı:** ek item şansı verir. Sandıkta ve portalda çalışmaz.
- **Balıkçı NPC'si (pity mağazası, 3 sekme):**
  - Biletler (Nemere / Razador / Jotun)
  - Yeşil Üçgen Kristal: 50.000 yang, beceriyi G yapar
  - Kırmızı Üçgen Kristal: 2,5 milyon yang, beceriyi P yapar
  - Yükseltme sekmesi
  - Tüketim sekmesi: Hırsız Eldiveni ve Altın Şans Parası, %180 yang ve drop
- **Perma Switcher:** Genel Satıcı'da yaklaşık 2,5 milyon yang.
- **Pazar Aynası:**
  - Faz B'deki offline shop'un DB core'a taşınmasıyla birlikte gelir.
  - Filtreler: isim, fiyat aralığı, Ortalama Hasar ve Beceri Hasarı minimumu, yığın, efsun filtresi ve kategoriler (Silah, Ekipman, Ruh Taşı, Muska, Mühür, Kostüm, Pet/Binek, Sandık).
  - Alt+X ile fiyat sorgulama.
- **Denge aracı:** `tools/economy_sim.py` saatlik yang ve drop beklentisini her içerik için simüle eder. Hedef bir "saatlik kazanç bandı" tablosu tutulur.

### 22. Arayüz ve QoL
- Mevcut QuickSystemToolbar ve hotkey'ler legacy fallback olarak korunur.
  Yeni gezinme sabit 12/10 simge sayısına bağlı değildir: Karakter & Build,
  Keşif & Görevler, Zanaat & Pazar, Koleksiyon & Yoldaş grupları; arama/favoriler.
- Hedef ağı: item/tarif → eksik malzeme → içerik kaynağı → giriş şartı → rota.
  İlk NAV-01 dilimi mevcut ekranlarla salt okunurdur; sahte hazır sistem göstermez.
- Envanter araması, güvenli kilit, kaynak/formül tooltip'i, önce/sonra karşılaştırma;
  isimli loadout ve gerçek çekirdek kaynağı HUD'u. Tahmin ile ölçüm ayrı etiketlidir.
- Beceri kozmetikleri/kostüm/binek Görünüm Arşivi'nde kaynak ve önizlemeyle bulunur.
  Gardırop ve kozmetik setler kalıcı güç bonusu vermez.
- Yolculuk Panosu günlük/haftalık seçim, telafi, reset açıklaması ve en çok üç HUD
  hedefi içerir. Seans Özeti net kazanç ve kişisel içerik rekorunu oyun içinde gösterir.
- Ayarlar aranabilir; yalnız desteklenen motor seçenekleri, Uygula/İptal/Varsayılan,
  değişim/restart açıklaması, geri alma, efekt profili ve çakışmasız tuş eşleme.
  UI ölçeği engine hitbox/font/clip testinden sonra açılır; boss uyarıları gizlenmez.
- Wiki/config, proto ve yetkili server catalog'undan üretilir; stale/eksik veri açıklanır.
  Mevcut switchbot/loot filter/biyolog/battlepass korunur; zanaat otomasyonu limitli,
  sunucu doğrulamalı ve açık maliyetlidir. Yeni oyun oynama makrosu bu UI işi değildir.
- Ekran ölçüleri, durumlar, erişilebilirlik, locale ve FPS kabulü
  [UI şartnamesi](design/NIHOR_VIDEO_ANALYSIS.md#ui-tasarım-şartnamesi) ve
  [DESIGN-01 görevlerinde](tasks/design-01-nihor-video-modernization.md) tanımlıdır.
  Her uygulama kendi faz PR'ında yapılır; bu plan güncellemesi runtime teslim değildir.

---

## TEKNİK ALTYAPI (tüm sistemler için ortak)
1. **Veri güdümlü config dosyaları** (`share/locale/english/`):
   - `emblem_proto.txt`, `rune_table.txt`, `aura_table.txt`, `spirit_table.txt`
   - `paragon.txt`, `portal.txt`, `prophecy.txt`, `talisman.txt`, `booster.txt`, `expedition.txt`
   - Hepsi `CGroupTextParseTreeLoader` ya da `starmap.cpp`'deki parser kalıbıyla okunur.
   - İstemciye `tools/gen_*_client.py` ile Python modülü üretilir. Sunucu ile istemci arasında CRC kontrolü yapılır.
2. **Yeni item tipleri ve pencereler** (`common/item_length.h`):
   - Tipler: `ITEM_EMBLEM`, `ITEM_PET_ARTIFACT`, `ITEM_TALISMAN`, `ITEM_SKILL_BOOSTER`, `ITEM_SIGIL`
   - Pencereler: `EMBLEM_INVENTORY`, `TALISMAN_INVENTORY`, `UPGRADE_INVENTORY` (10 sayfa)
   - İstemcide `Packet.h` ve `PythonItem` bunlara göre güncellenir.
3. **Yeni sistemlerde paket kuralı:** "chat command" yerine `CG/GC` paketleri kullanılır. Battle pass ve offline shop da sırayla buraya taşınır.
4. **Migration'lar:**
   - 006: FAZ 1 offline shop transaction/journal, teslim ve revision altyapısı
   - 007: Paragon
   - 008: 9 efsun slotu
   - 009: pet_data
   - 010: skill_rune
   - 011: portal / prophecy
   - 012: expedition
5. **Performans:** pulse döngüleri sadece aktif oyuncu setleri üzerinde döner. Ağır SQL işlerinin oyun thread'inde çalışmaması için DB core / async kullanılır.
6. **Git LFS:** `Metin2.exe`, `*.lib` ve PDF'ler LFS'e alınır. `.gitattributes` buna göre düzenlenir.

---

## YOL HARİTASI (sıra ve bağımlılıklar)
| Faz | İçerik | Bağımlılık |
|---|---|---|
| **0** | GitHub merge, push, referanslar, MASTER_PLAN.md | – |
| **1** | Teknik borç. Faz B: offline shop DB core'a taşınır, vnum araması, süre dolumu. Faz C: battle pass v2. Faz D: mob seviyesi uint16, `LVDELTA` ve stat düzeltmeleri. Faz E: switchbot kuralları, Alternative Arts ayarı, LFS. | 0 |
| **2** | 1-300 deneyimi: exp eğrisi, harita rotası, başlangıç sandığı, F5 yüzük, Balıkçı NPC | 1 |
| **3** | Paragon (4 sayfa) ve Yıldız Haritası'nın Paragon'a bağlanması, içerik kapıları | 1 |
| **4** | 9 efsun slotu, küreler, Yeşil/Mavi Gem, Ruh Taşları (Dragon Soul uyarlaması) | 1 |
| **5** | **Mühür motoru** (Alternative Arts'tan): ilk 2 sınıfın 24 mühürü (Savaşçı) + aura + ruh. Sonra kalan 72 mühür sınıf sınıf eklenir. | 3, 4 |
| **6** | Göksel Yazıtlar (rünler) | 5, 7 (migration sırası) |
| **7** | Pet 1-500, Pet Mastery ağacı, artefaktlar, Yoldaş mühürleri | 3 |
| **8** | Portallar (3 tip, kademe, infüzyon, modifikatör) ve Kehanetler | 5, 7 |
| **9** | Zindan merdiveni (Taliko → Kahraman → Takım Seferi), Ödül Sandıkları | 8 |
| **10** | Tılsımlar, Güçlendiriciler, Kutsama Yüzüğü, gear merdiveni tamamlanması | 4 |
| **11** | Sefer sistemi, Sigiller | 9 |
| **12** | Wiki ve simülatörler, ekonomi simülasyonu, denge turu | hepsi |

Yerel oynanabilir teslim sırası ve güncel durum: [LIVE_IMPLEMENTATION_PLAN.md](LIVE_IMPLEMENTATION_PLAN.md).
Pet FAZ 7, migration 009 bağımlılığı nedeniyle rün FAZ 6 (010) öncesinde uygulanır.
Portal 011 ve sefer 012 rezervasyonları içerik bağımlılığıyla eşleşir.

Her faz kendi branch'inde geliştirilir (`feature/<faz>`). Faz sonunda review yapılır, sonra merge.

---

## Doğrulama
- **Her faz sonunda:**
  - Sunucu ve istemci CMake derlemesi hatasız (VS2022 cmake yolu).
  - Migration uygulanır.
  - `_oyna.bat` ile açılır, syserr temiz olmalı.
  - GM karakterle senaryo testleri yapılır.
- **Sistem testleri:**
  - **Paragon:** P0 → P1000 exp ve puan doğru. Relog ve kanal değişiminde veri korunuyor. Build kaydet/yükle çalışıyor.
  - **Mühür:** takılan her mühürün etkisi `test_server` loguyla doğrulanır. Rezonans 3/6 bonusu stat penceresinde görünür. Roll inceltme sadece seçilen satırı değiştirir.
  - **9 efsun:** item kaydet/yükle, offline shop ve ticaret sonrası 9 slotun hepsi korunuyor.
  - **Portal:** kademe artışı ve kilit çalışıyor. Süper-Elit şansı kademeden bağımsız. Boss HP'si `int32` sınırını aşmıyor (Seçenek A).
  - **Ekonomi:** `tools/economy_sim.py` çıktısı hedef bantta.
- **Denge:** `tools/emblem_sim.py` ile 16 ekolün DPS ve temizleme puanları PDF'deki sınıf puan tablosu formatında raporlanır. Hedef: hiçbir ekolün oynanmaz durumda kalmaması.

## Kullanıcının ek kapsamı: modern oyun arayüzü

2026-10-06 talebiyle tüm UI, eşya deneyimi, zindan/boss ekranları ve grafik
ayarları modernize edilir. Uygulama sırası, kabul kriterleri ve elle testler
[UI_MODERNIZATION_PLAN.md](UI_MODERNIZATION_PLAN.md) içindedir. UI fazları ayrı
PR'larda yürür; mevcut oyun fazları ve sunucu doğrulaması kuralları korunur.

## Kapsam dışı
PvP (Azphel PvP ağacı, turnuva, arena), Lycan, Prestige, ağ şifrelemesi.
