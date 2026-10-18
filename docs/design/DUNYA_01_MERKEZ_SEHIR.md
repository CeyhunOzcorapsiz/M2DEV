# DÜNYA-01 — Merkez Şehir Bölge Düzeni ve Mimari Tasarım Şeması

Bu doküman, [Büyük Revizyon Planı](OVERHAUL_PLAN.md) §6 ve [09-grafik-dunya](../../tasks/overhaul/09-grafik-dunya.md) kapsamında tanımlanan **DÜNYA-01 İşlevsel Merkez Şehir** mimarisini ve bölge yerleşimini belirler.

---

## 1. Amaç ve Çözülen Sorun

Metin2'nin klasik 1. ve 2. köy merkezlerinde tüm dükkanlar, NPC'ler ve oyuncular tek bir noktada (meydan / gardiyan çevresi) üst üste yığılmakta; bu durum FPS'nin 14–19'a düşmesine ve zemin görünürlüğünün tamamen kaybolmasına yol açmaktadır.

**DÜNYA-01**, şehri işlevsel olarak 4 ana mahalleye ayırarak yoğunluğu dağıtır ve [GFX-03 Performans](../../reference/PERF_CROWD.md) LOD mimarisiyle entegre çalışır.

---

## 2. Dört Ana Mahalle ve Yerleşim

```
                   [ KUZEY KAPISI ]
                          |
             +-------------------------+
             |     GEÇİT MEYDANI       |
             |   (Zindanlar & Atlas)   |
             +------------+------------+
                          |
+-------------------------+-------------------------+
|     ZANAAT MAHALLESİ    |      PAZAR AVLUSU       |
|  (Demirci, Biyolog,     |   (Offline Dükkanlar,   |
|   Simya & İnceltme)     |    Piyasa Merkezi)      |
+-------------------------+-------------------------+
                          |
             +------------+------------+
             |     YOLDAŞ BAHÇESİ      |
             |    (Petler & Binekler)  |
             +-------------------------+
                          |
                   [ GÜNEY KAPISI ]
```

### Bölge 1: Pazar Avlusu (Market Courtyard)
- **İşlev:** Çevrimdışı pazarların (`uiofflineshop.py`) ve oyuncu ticaretinin toplandığı geniş taş döşeli pazar alanı.
- **Optimizasyon:**
  - Standart devasa pazar modelleri yerine düzenli sokak tezgâhları (`shop_stall`).
  - GFX-03 pet/pazar seyreltme devrede: Uzaktaki tezgâhların isimlikleri ve karmaşık efektleri culled edilir.
  - Pazar Aynası (F11) terminali meydanın merkezinde yer alır.

### Bölge 2: Zanaat Mahallesi (Crafting Quarter)
- **İşlev:** Ekipman üretimi, arındırma, efsunlama ve biyolog araştırmaları.
- **Yerleşen NPC'ler:**
  - **Usta Demirci:** Gelişmiş yükseltme ve arındırma tezgâhı (K14: Başarısızlıkta kırılma yok, garanti barı).
  - **Kadim Simyager:** Mühür tozu dönüştürme ve cevher saflaştırma.
  - **Biyolog Chaegirab:** Numune teslimatı ve araştırma laboratuvarı.
  - **Kumaş ve Deri Ustası:** Gardırop ve kozmetik transmog üretimi (`uiwardrobe.py`).

### Bölge 3: Geçit Meydanı (Portal Plaza)
- **İşlev:** Keşif rotaları, zindan girişleri ve Kadim Geçitler ağı.
- **Yerleşen Objeler ve NPC'ler:**
  - **Kadim Geçit Portal Taşı:** `uiancientportals.py` Atlas arayüzünü tetikler.
  - **Zindan Muhafızı:** Grup Bulucu (`uilfg.py`) ve zindan kayıt terminali.
  - **Teleport Sunağı:** F5 Keşif Haritası rotalarına geçiş noktası.

### Bölge 4: Yoldaş Bahçesi (Companion Sanctuary)
- **İşlev:** Evcil hayvanlar (Pet), binekler ve yan meslek dinlenme alanı.
- **Yerleşen NPC'ler ve İstasyonlar:**
  - **Yoldaş Eğitmeni:** Pet rolleri ve seviye geliştirme.
  - **Seyis:** Asker at, binek mühürleri ve zırhlı binek bakımı.
  - **Balıkçılık Göleti & Maden Ocağı:** Yan meslek ritim mini-oyun alanı (`uiminigamegathering.py`).

---

## 3. İstemci ve Sunucu Entegrasyonu

1. **Koordinat Eşleme:** Harita scriptlerinde her mahalle için bağımsız spawn ve guard alanları tanımlanır.
2. **Kamera & Görüş:** Şehir içinde kamera yüksekliği +60 birim artırılarak binaların ve sokak tezgâhlarının estetik görünümü sağlanır.
3. **DX9 ve Unity Köprüsü:** Bu şema hem mevcut DX9 harita düzenleyicileri hem de Unity U04 istemci sahnesi için resmi yerleşim standardıdır.
