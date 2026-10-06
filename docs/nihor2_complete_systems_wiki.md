# 📖 Nihor2 (Chronicles of Jinteia) — Kapsamlı Sistem & Wiki Analizi

Bu doküman, `https://nihor2.com` web sitesinin ve YouTube gameplay videolarının derinlemesine analizi sonucunda çıkarılmış tüm oyun sistemlerini, veri yapılarını ve mekaniklerini içerir.

---

## 🧭 1. Genel Site & Sistem Mimarisi

Nihor2 Wiki ve oyun altyapısı aşağıdaki temel bileşenlerden oluşur:

| Modül | Yol (Slug) | Kategori | Temel İşlev |
| :--- | :--- | :--- | :--- |
| **Emblems** | `/emblems` | Database | Sınıf, Pasif Rün, Aura, Spirit ve Companion amblemleri |
| **Skilltree** | `/skilltree` | Tools | 5 Daevanion Tanrı Ağacı ve Pet Mastery yetenek ağacı |
| **Loot Analyzer** | `/loot-analyzer` | Tools | Oyun `.log` dosyalarını okuyarak saatlik Yang ve drop analizi |
| **Chest Gamble** | `/chest-gamble` | Simülasyon | Amblem sandıklarının simülasyonu, oranları ve animasyonları |

---

## 🌳 2. Daevanion & Pet Yetenek Ağaçları (`/skilltree`)

Nihor2, klasik seviye puanı dağıtımı yerine Aion esintili **Daevanion** sistemi ve **Pet Mastery** ağacı kullanır:

### A. 5 Daevanion Yetenek Ağacı
Her ağaç belirli bir dövüş arketipini ve oyun tarzını destekler:
1. **Nezekan Ağacı (`daevanion-nezekan`):**
   * *Rol:* Ağır Savunma, Bloklama, Hasar Azaltma ve Tehdit (Aggro) yönetimi.
   * *Temel Bonuslar:* Maksimum HP %, Fiziksel Hasar Direnci %, Bloklama Şansı %.
2. **Zikel Ağacı (`daevanion-zikel`):**
   * *Rol:* Saf Fiziksel Saldırı, Zırh Delme ve Ezici Darbeler (Crushing Blows).
   * *Temel Bonuslar:* Ortalama Zarar %, Canavar Direnci Kırma %, Yakın Dövüş Hasarı.
3. **Vaizel Ağacı (`daevanion-vaizel`):**
   * *Rol:* Büyü Gücü, Element Hasarı ve Mana Sinerjileri.
   * *Temel Bonuslar:* Büyülü Saldırı Değeri, Elementel Güç %, Beceri Hasarı %.
4. **Triniel Ağacı (`daevanion-triniel`):**
   * *Rol:* Çeviklik, Hareket Hızı, Kritik/Delici ve Kombo Hızı.
   * *Temel Bonuslar:* Kritik Vuruş Hasarı %, Saldırı Hızı, Işınlanma/Flicker mesafe artışı.
5. **Azphel Ağacı (`daevanion-azphel`):**
   * *Rol:* Karanlık Güçler, Hayat Çalma (Life Leech), İnfaz (Execution) ve Şans.
   * *Temel Bonuslar:* Düşük canlı hedeflere infaz hasarı %, Can Çalma %, Eşya Düşürme Şansı %.

### B. Pet Mastery Ağacı (`pet`)
* **Puan Kaynağı:** `internal-mastery-points` (Evcil hayvanın seviye atlaması ve savaşa katılmasıyla kazanılır).
* **Gereksinimler:** Belirli düğümler için özel yükseltme nesneleri (`133911`, `133913`, `177138`).
* **Kazanımlar:** Sahibine aktarılan pasif statlar (% Ortalama Hasar, % Metin Gücü, Otomatik Toplama menzili, Otomatik İksir verimliliği).

---

## 🛡️ 3. Amblem Sistemi (`/emblems`)

Karakterin orijinal Metin2 becerilerini ARPG mekaniklerine dönüştürür.

### A. Sınıf Amblemleri (Class Emblems)
* **Ninja (Bıçakçı):**
  * *Art of the Unique Combo:* Bekleme süresini kaldırır, *Flicker Strike* ışınlanma menzilini 24 metreye kadar uzatır.
  * *Alternative Combo Art:* Vuruşlarda %50 şansla Şarj üretir, 5 katmanlı **Shadow Momentum** biriktirir (+%65 toplam hasar).
  * *Tactical / Mighty Implosion:* Hedeflerin patlamasını tetikler ve canavarlar arasında seken *Flicker Chain* başlatır.
  * *Venomous Veil:* Kamuflajı zehir aurasına dönüştürür, +%500 Flicker Strike hızı verir.
* **Savaşçı (Bedensel & Zihinsel):**
  * *Dread Reaper:* Normal vuruşlarda %59 şansla otomatik *Üç Yönlü Kesme* tetikler, Frenzy yükleri biriktirir.
  * *Cyclone Art / Cyclone Devil:* *Kılıç Çevirme* becerisini açılıp kapanabilen sürekli kasırgaya çevirir, canavarları içine çeker.
  * *Repeating Eruption:* *Yere Vurma* alanında 10-30 kez ardışık patlamalar tekrarlanır.
  * *Presence of Thorns:* Pasif diken aurası, etraftaki yaratıklara sürekli hasar yansıtır.
* **Sura (Kara Büyü & Büyülü Silah):**
  * *Black Flame Aura:* Karanlık Koruma açıkken 130 metre çapında canavarları eriten sürekli alev halkası.
  * *Dividing Flames & Consuming Detonation:* Ateş Hayaleti öldürdüğü hedeflerden 14 farklı yöne Karanlık Vuruş patlatır.
  * *Fantastic Whirlwinds:* Ejderha Dönüşü serbest dolaşan vakum hortumları yaratır.
* **Şaman (İyileştirme & Ejderha Gücü):**
  * *Spirit of Thunder:* Yıldırım atıldığında sahaya elektrik alanları oluşturan Yıldırım Hayaleti çağrılır.
  * *Falling Stars:* Ejderha Kükremesi gökten 15 meteor yağdıran meteor fırtınası başlatır.

### B. Pasifler (Celestial Runes)
Doğrudan becerilerin içine soketlenen 5 modifikasyon türü:
1. **Skill Level +10:** Tavan beceri seviyesi sınırı artışı.
2. **Hits 1x More:** Becerinin vuruş sayısını 1 artırır.
3. **Charges +2:** Cooldown yerine depolanan şarj sayısı.
4. **Blood Price:** SP yerine HP tüketerek +%15 ekstra hasar.
5. **Splash Radius +50%:** Alan vuruş çapı genişlemesi.

### C. Aura & Spirit Emblemleri
* **Mana Illusion:** Alınan hasarın %14'ünü SP'den düşürür (Mind Over Matter stili).
* **Executioner:** Canı %28 altındaki canavarlara +%23 infaz hasarı.
* **Relentless:** Tek bir hedefe her ardışık vuruşta çarpan hasar artışı.
* **Spirit Emblemleri:** *Elemental Dust* ile Efsaneviye yükseltilerek saf stat (+%20 Ort, +%20 Kritik, +300 Saldırı) verir.

---

## 📊 4. Ganimet Analizcisi (Loot Analyzer — `/loot-analyzer`)

İstemcinin ürettiği `.log` dosyalarını okuyarak çalışan oyun içi ve web analitik aracı:
* **Oyun İçi Ayar:** `Seçenekler → Arayüz → Genel → "Yang ve Eşya Düşüşlerini Ekstra Pencerede Göster"`.
* **Metrikler:**
  * Toplam Yang kazancı ve Saatlik Yang hızı (`Yang / saat`).
  * Eşya değeri (KK cinsinden), harcamalar ve net kâr.
  * Aktif oyun süresi ve toplam süre takibi.
  * Zaman filtreleri: Son 1 Saat, 24 Saat, 7 Gün, 30 Gün ve Tümü.
  * Düşen eşya arama ve favorilere (Bookmark) ekleme.

---

## 🎲 5. Sandık Kumarı & Drop Simülatörü (`/chest-gamble`)

* **Desteklenen Sandıklar:** Class Emblem Sandıkları, Passive Rune Sandıkları, Aura Sandıkları, Spirit Sandıkları.
* **Açılış Miktarları:** 1, 5, 10, 25, 50 adet tek tıkla açma.
* **Seçenekler:** Animasyon, Ses, 2x Hız, "Hepsini Göster" (Reveal All) ve "Hepsini Al" (Collect All).
* **Geçmiş (History):** Açılan tüm eşyaların sayfa sayfa dökümü ve nadirlik oranları.
