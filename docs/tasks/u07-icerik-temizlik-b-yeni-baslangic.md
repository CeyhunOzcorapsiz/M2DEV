# U07: İçerik Temizliği B ve Yeni Başlangıç Akışı

## 1. Görev Özeti ve Kapsam

`docs/UNITY_PVE_PLAN.md` Bölüm 4 (Eski İçerik ve Görev Temizliği) ve Bölüm 5 (İlk 30 Dakika Oynanabilir Dilimi) doğrultusunda:
- Oyuna ilk girişte karmaşık, çöp veya demode eşyalar yerine temiz, fonksiyonel ve tutarlı bir PvE başlangıç seti tanımlandı.
- Yeni mühür motoruna (`ENABLE_SEAL_VAULT`, `ENABLE_EMBLEM_V2`) uyumlu olarak, her sınıfa kendi başlangıç çekirdek mührü (Core Seal) ve at seviyesi (Zırhlı At / Level 11) verildi.
- İlk 30 dakikayı yönlendiren, oyuncuyu Köy Gardiyanı, Mühür Kasası, temel avlanma ve Zindan Merdiveni döngüsüyle tanıştıran **Çırak Rehberi** (`new_player_guide.quest`) yazıldı ve derlendi.
- Bütün başlangıç eşyaları, mühür tipleri ve görev kayıtları `tools/tests/new_player_flow/check_new_player_flow.py` ile otomatik test kapsamına alındı.

---

## 2. Başlangıç Paketi (`give_basic_weapon_new.quest`)

| Kategori | Eşyalar (+9 / Sabit) | Açıklama |
|---|---|---|
| **Silahlar (+9)** | Kılıç (19), Hançer (1009), Yay (2009), Çan (7009), Yelpaze (5009), 200x Tahta Ok (8000) | Sınıf gereksinimine uygun tam set +9 başlangıç silahları. |
| **Zırhlar (+9)** | Keşiş Plaka (11209), Gök Mavisi Takım (11409), Ağıt Plaka (11609), Gök Mavisi Elbise (11809) | Sınıfa göre otomatik giyilebilir +9 zırhlar. |
| **Kasklar (+9)** | Geleneksel Miğfer (12209), Deri Kapşon (12349), Kanlı Kask (12489), Keşiş Şapkası (12629) | Sınıfa göre otomatik +9 kasklar. |
| **Takılar (+9)** | Savaş Kalkanı (13009), Deri Çizme (15009), Tahta Bilezik (14009), Tahta Kolye (16009), Tahta Küpe (17009) | Tam takım +9 takı seti. |
| **Tüketim & Binek** | 200x Kırmızı İksir(B) (27003), 200x Mavi İksir(B) (27006), 5x Hız İksiri (27112), 5x Saldırı İksiri (27115), 20x Işınlanma Yüzüğü (22010), At Resmi (50051), Çırak Sandığı I (59000) | Akıcı seviye atlama ve binek kullanım desteği. |
| **Sınıf Mührü** | Savaşçı: Kızıl Tempo (205000)<br>Ninja: Gölge Adımı (205040)<br>Sura: Büyülü Keskinlik (205080)<br>Şaman: Ejderha Nefesi (205120) | Mühür kasasına entegre sınıf çekirdek mührü (`SEAL_SCHOOL`). |
| **Ekonomi & At** | 200,000 Yang, At Seviyesi 11 (Zırhlı At), Binicilik Becerisi 11 | Başlangıç masrafları ve hızlı hareket imkanı. |

---

## 3. İlk 30 Dakika — Çırak Rehberi (`new_player_guide.quest`)

Görev Akışı:
1. **Adım 1: Köy Gardiyanı ile Tanışma**: Oyuncu oyuna girdiğinde bildirim alır ve Köy Gardiyanı'na yönlendirilir.
2. **Adım 2: Mühür Kasası Eğitimi**: Gardiyan, oyuncuya Mühür Kasasını (`U` tuşu / Arayüz) ve sınıf çekirdek mührünü tanıtır.
3. **Adım 3: Temel Av Görevi**: Oyuncudan 5 adet Yabani Köpek (Vnum 101) avlaması istenir. Av tamamlandığında oyuncuya 15,000 EXP, 50,000 Yang ve 10x Yeşil İksir verilir.
4. **Adım 4: Zindan ve Sefer Merdiveni**: Gardiyan zindan akışını (`ENABLE_DUNGEON_FLOW`), Sefer Sigillerini ve bilet sistemini anlatarak oyuncuya **1x Zindan Geçiş Bileti** (Vnum 71095) takdim eder.

---

## 4. Doğrulama ve Test Kanıtı

1. **Quest Derlemesi (`make.py`):**
   - 198 görev dosyasının tamamı qc ile derlendi.
   - `new_player_guide.quest` hatasız derlenerek `object/state/new_player_guide` oluşturuldu.

2. **Otomatik Kural Doğrulama (`tools/tests/new_player_flow/check_new_player_flow.py`):**
   - `give_basic_weapon_new.quest` içindeki 28 eşya vnum'unun `item_proto.txt` üzerinde varlığı doğrulandı.
   - 4 sınıf çekirdek mührünün `ITEM_EMBLEM` / `SEAL_SCHOOL` tipi doğrulandı.
   - `locale_list` içerisinde `new_player_guide.quest` kaydı ve `object/state` durumu doğrulandı.

3. **CI Entegrasyonu:**
   - `.github/workflows/ci.yml` sparse checkout ve test adımlarına eklendi.
