# DÜNYA-02: Yeşim Kapı (merkez şehir) ve Faz B dikey dilimi

Durum: **taslak, kullanıcı onayı bekliyor** (2026-10-23).
Bağlam: K30 (merkez şehir + zindan kapıları), K31 (yeni vnum dünyası), plan Faz B.
DUNYA_01'deki dört mahalle fikri korunur; o belge eski haritayı varsayıyordu, bu belge onun yerini alır.

## 1. Kullanıcı kararları (2026-10-23)

| Konu | Karar |
|---|---|
| Krallıklar | Kalkar. Herkes aynı şehirde ve aynı haritalarda (K32). |
| Şehir | Sıfırdan yeni harita. |
| İlk 3 zindan | Maymun (Sv 1–30), Örümcek (Sv 30–60), Şeytan Kulesi (Sv 60–90). |
| İlk 2 bölge | Jayang ovası (`metin2_map_a3`, Sv 1–30), Üç Yol vadisi (`map_n_threeway`, Sv 30–60). |

## 2. K32: Krallıklar kalkar
- Karakter oluşturmada krallık seçimi ekranı kalkar. Herkes tek bir "yerleşik" değerle kaydedilir (DB'de `empire` sütunu 1 kalır, mantık onu okumaz).
- Kapanan krallık kuralları:
  - harita giriş kilitleri;
  - farklı krallık sohbet karıştırması;
  - krallık savaşı ve krallık bayrakları;
  - "başka krallığın topraklarında" ceza ve uyarıları;
  - parti ve lonca krallık kısıtları.
- Krallık armaları (Gemini ile üretilen ejderha, şahin ve kaplan) silinmez; ileride unvan veya kozmetik olarak kullanılabilir.
- PvP yok: krallıksız dünyada oyuncu öldürme açılmaz (CLAUDE.md #7).

## 3. Yeşim Kapı: yeni şehir haritası

### Boyut ve konum
- **Harita:** `metin2_map_yesimkapi`.
  - 2×2 alan, yani 51 200 × 51 200 birim (yaklaşık 512 m kare).
  - Dünya konumu boştaki bir aralıkta, (1 280 000, 1 280 000).
  - Harita indeksi 400.
- Arazi ve doku seti mevcut dosyalardan gelir (yeşil ova ve taş döşeme dokuları); yeni doku gerekmez.
- Binalar mevcut bina kütüphanesinden (`Property`, 1084 nesne) yerleştirilir: evler, pagoda, duvar, kapı, fener, ağaç, tezgâh.

### Yerleşim (kuzey yukarı)
```
                 [ ZİNDAN TERASI ]  ← yükseltilmiş, merdivenli
          Maymun kapısı · Örümcek kapısı · Şeytan Kulesi kapısı
          (ileride: Yarık kapısı, boss odaları)
                          │
   ┌──────────────┬───────┴────────┬──────────────┐
   │ ZANAAT       │  KAPI MEYDANI  │  PAZAR       │
   │ MAHALLESİ    │ görev panosu,  │  AVLUSU      │
   │ demirci,     │ şehir rehberi, │ tezgâhlar,   │
   │ rün atölyesi,│ zindan listesi │ depocu,      │
   │ simyacı,     │ taşı, grup     │ posta,       │
   │ görünüm      │ bulucu         │ pazar aynası │
   │ salonu       │                │              │
   ├──────────────┴───────┬────────┴──────────────┤
   │ YOLDAŞ BAHÇESİ       │  DOĞUŞ AVLUSU          │
   │ seyis, yoldaş        │  yeni karakter burada  │
   │ eğitmeni, gölet      │  başlar; beceri        │
   │ (balıkçılık)         │  öğretmenleri          │
   └──────────┬───────────┴──────────┬────────────┘
        [ BATI KAPISI ]         [ GÜNEY KAPISI ]
        → Üç Yol (Sv 30+)       → Jayang ovası (Sv 1+)
```
- **Su:** şehri batıdan doğuya kesen dar bir kanal, üstünde iki köprü. Bölgeleri ayırır, haritaya derinlik katar.
- **Sur:** dört yanda duvar. Geçiş yalnız kapılardan ve terastan.
- **Güvenli bölge:** şehrin tamamı. Canavar yok, savaş yok.

### NPC yerleşimi
`NPC_AUDIT.md`'deki "hub" sınıfındaki 36 NPC türü burada, her biri **bir kez** yer alır (eski haritalarda 117 spawn vardı).
- **Beceri öğretmenleri:** 24 kopya tek bir "Öğretmenler Avlusu"nda 8 sınıf öğretmenine iner. Her öğretmen kendi sınıfının iki dalını öğretir.
- **Yeni hizmetler:**
  - **Rün Atölyesi ustası:** atölye işlemleri bu NPC'nin yanında yapılır; sunucu mesafe denetler.
  - **Görev panosu:** Faz C.
  - **Zindan muhafızı:** zindan listesi penceresi ve grup bulucu.
- **Kapılar:** her zindan kapısı bir portal nesnesi ve bir NPC'dir. Tıklayınca zindan kartı açılır: zorluk, rekor, giriş. Seviye ve giriş sayısı sunucuda kontrol edilir.

### Neden sıfırdan, farkımız
| Eski köy | Yeşim Kapı |
|---|---|
| Her krallığa ayrı köy; oyuncular üçe bölünür | Tek şehir; herkes aynı yerde |
| Dükkânlar tek meydanda üst üste, FPS düşer | Dört mahalle, hizmetler dağıtılmış; kalabalık yayılır |
| Zindana gitmek için harita harita yürüme | Zindanlar şehrin terasından, kartlı kapılarla |
| 7 silahçı, 26 balıkçı kopyası | Her hizmet bir kez, haritada işaretli |

## 4. Harita üretim hattı (`tools/world/`)
Harita editörü kullanılmaz; üçüncü taraf çalıştırılabilir dosya indirilmez. Şehir **kodla** tanımlanır, her çalıştırmada aynı dosyalar üretilir.

1. **Yerleşim tanımı** (`tools/world/yesimkapi.json`):
   - mahalle dikdörtgenleri, yollar, kanal, sur, kapılar, teras;
   - bina ve NPC noktaları (property adı, konum, dönüş).
2. **Üretici** (`tools/world/build_map.py`) yazdığı dosyalar:
   - **İstemci, her alan için:** `height.raw`, `tile.raw`, `attr.atr`, `water.wtr`, `shadowmap.raw`, `areadata.txt`, `areaproperty.txt`, `minimap.dds`; ayrıca harita için `setting.txt` ve `mapproperty.txt`.
   - **Sunucu:** `Setting.txt`, `Town.txt`, `server_attr`, `npc.txt`. `server_attr` LZO1X ile kodlanır; yalnız literal bloklu geçerli bir akış üretilir, ek kütüphane gerekmez.
   - **Kayıtlar:** `map/index`, `atlasinfo.txt`, CONFIG `MAP_ALLOW`, istemci harita listesi, minimap/atlas görseli.
   - Dosya biçimleri istemci ve sunucu yükleyicilerinden doğrulandı:
     - `height` 131×131 WORD;
     - `tile` 258×258 BYTE;
     - `attr` 6 bayt başlık (sihirli sayı 2634) + 256×256;
     - `water` 7 bayt başlık (5426) + 128×128 + katman yükseklikleri;
     - `server_attr` sektör başına LZO.
3. **Bina engeli:** sunucu yürünebilirliği `server_attr`'den okur. Her bina türünün taban izi (dikdörtgen veya daire) tanımda tutulur ve engel olarak yazılır.
4. **Önizleme:** üretici yukarıdan bir PNG çizer (yollar, binalar, NPC'ler, engel). İnceleme ve onay bu görselle yapılır.
5. **Doğrulama:**
   - istemcide `syserr` temiz;
   - sunucu `server_attr` yüklemesinde hata yok;
   - probe ile şehirde yürüyüş ve ekran görüntüleri;
   - NPC tıklama; kapıdan zindana giriş.

## 5. Bölgeler ve zindanlar (dilimin geri kalanı)
- **Jayang ovası (Sv 1–30) ve Üç Yol (Sv 30–60):**
  - arazi korunur;
  - eski NPC'ler `NPC_PLAN`'a göre temizlenir;
  - canavar yerleşimi seviye bandına göre yeniden yazılır;
  - her bölgede bir dünya boss'u;
  - bölgeden şehre dönüş kapısı.
- **Zindanlar:** Maymun, Örümcek, Şeytan Kulesi. Mevcut haritalar kullanılır. Her zindan şunları alır:
  - Normal/Usta/Efsane;
  - aşama akışı (DungeonFlow);
  - rün düşmeleri (K29);
  - zindan günlüğü kartı;
  - şehirdeki kapıdan giriş.
- **Görev rotası:** şehir rehberi → bölge zinciri → bölge zindanı → boss. Her bant için bir zincir. Eski görevler arşive gider.

## 6. Uygulama sırası
1. Bu belge ve üretici; önizleme PNG'si → **onay**.
2. Haritanın oyuna girmesi: index, atlas, `MAP_ALLOW`, yeni karakterin doğuş noktası; yürüyüş testi.
3. K32 krallık kaldırma (sunucu kuralları + oluşturma ekranı).
4. NPC'lerin şehre taşınması, eski köylerden kaldırılması.
5. Zindan kapıları ve zindan kartları.
6. Bölgelerin yeniden doldurulması ve görev zinciri.

## 7. Açık sorular
- Şehir adı: "Yeşim Kapı" (arayüzün Yeşim temasıyla aynı aile). Farklı bir ad istenirse yalnız metinler değişir.
- Eski krallık köyleri (map 1/21/41): bölge olarak mı kalsın, kapansın mı? Öneri: kapansın. Jayang ve Üç Yol yeterli, kalan bölgeler Faz E'de gelir.
