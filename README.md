# ⚔️ M2DEV — Nihor2 × Celestial World 2.0 Hibrit Core (x64 / Seviye 300)

**M2DEV**, modern C++20 ve Python 3.14 mimarisiyle sıfırdan modernize edilmiş, tam yerel **64-bit (x64)** mimarisine taşınmış yeni nesil Metin2 hibrit oyun sunucusudur.

Proje, **Nihor2**'nin kararlı motorunu, **Celestial World 2.0**'ın yüksek seviye eşya/harita içeriklerini ve **Origins2** referanslı modern yaşam kalitesi (QoL) sistemlerini birleştirir. Sonsuz ve dengesiz Paragon/Prestige grind'ı yerine, tavanı belirli ve stratejik rol dağılımı sağlayan **Yıldız Haritası (Star Map)** ilerleme sistemi içerir.

---

## 🏛️ Mimari ve Teknolojik Özellikler

| Alan | Özellik | Detay |
| :--- | :--- | :--- |
| **Mimari** | **%100 Yerel 64-bit (x64)** | Client (`Metin2_Release.exe`) ve Server (`game.exe`, `db.exe`) AMD64 PE `0x8664` |
| **Standartlar** | **C++20 / MSVC 17 / CMake** | Modern CMake tabanlı çok çekirdekli derleme |
| **Betik Motoru** | **Python 3.14 x64** | İstemci ve sunucu betiklerinde modern Python 3.14 entegrasyonu |
| **Veritabanı** | **MariaDB 13.0** | Yüksek performanslı asenkron ve direkt sorgu motoru |
| **Seviye Sınırı** | **Seviye 300 (16-bit WORD)** | Tüm paketlerde, yapılarda ve tablolarda `uint16_t` seviye desteği |
| **Arşivleme** | **Modern .pck Formatı** | Çift kademeli LZO & LZ4 sıkıştırmalı otomatik paketleme |

---

## 🌌 Entegre Sistemler ve Kısayollar

| Kısayol | Sistem | Durum | Açıklama |
| :---: | :--- | :---: | :--- |
| **`F5`** | **Sunucu Tabanlı Efsun Botu (Switchbot)** | ✅ | 5 slotlu, anti-dupe eşya kilitlemeli (`Lock(true)` + `IsExchanging()`), çift alternatif hedefli, 250ms hassas döngülü bot. |
| **`F6`** | **İstemci Eşya Filtresi (Loot Filter)** | ✅ | `CPythonItem` ve `CPythonPlayer` seviyesinde anında yer eşyası ve tıklama filtreleme (9 kategori, +0 ile +9 kademe eşiği). |
| **`F7` / `X`** | **Yıldız Haritası (Star Map / Constellation Tree)** | ✅ | Seviye 300 sonrası 4 takımyıldızda (Kılıç, Kalkan, Avcı, Talih) 160 düğümlük ağaç; 3 hazır build kaydetme/yükleme slotu. |
| **`F8`** | **Uzaktan Biyolog Sistemi** | ✅ | 12 aşamalı görev serisi, Araştırmacı İksiri (%90 şans), Süre Sıfırlama İksiri, Lv 92/94 seçmeli bonuslar ve kalıcı affectler. |
| **`F9`** | **Zindan Takip & Işınlanma (Dungeon Info)** | ✅ | 10 büyük zindan için giriş bileti kontrolü, soğuma süresi takibi ve tek tıkla zindan kapısına ışınlanma. |
| **`F10`** | **Sezonluk Savaş Bileti (Battle Pass)** | ✅ | 7 görev tipi, 20 seviyeli Ücretsiz & Premium ödül kanalları, "Tümünü Al" desteği. |
| **`F11`** | **Çevrimdışı Pazar & Merkezi Piyasa** | ✅ | Cross-channel DB-Core mimarili çevrimdışı pazar kurma, kapatma, Yang çekme ve uzaktan anında piyasa arama/satın alma. |

---

## 🏰 Celestial World 2.0 İçerikleri

* **Haritalar:** Şeytan Kulesi Yeraltı Mezarlığı (`metin2_map_zombietower` - Map 360) ve Seviye 140+ Yüksek Seviye Farm Haritası (`hightlevel_farm_map` - Map 361).
* **Zırhlar & 3D Modeller:** 5., 6. ve 7. Seviye Celestial zırhları, Hwang ve Zin zırhları (tüm 4 sınıf için MSM ShapeData tanımlı).
* **Silahlar:** Zin, Kutsal Ejderha, Ruh ve Ölüm kılıçları ve yayları.
* **Taşlar:** Celestial World +5 ve +6 taş yükseltmeleri (`28530-28543`, `28600-28613`) aktif efsun değerleriyle protolarda tanımlı.
* **Düşme Tabloları:** Zombi Kralı Sandığı (`51081`) ve Zombi Kanı (`85119`) zanaat ve evrim ağaçları.

---

## 📂 Dizin Yapısı

```
M2DEV/
├── m2dev-server-src/       # C++20 x64 Sunucu Kaynak Kodları (game, db, shared libs)
├── m2dev-client-src/       # C++20 x64 İstemci Kaynak Kodları (UserInterface, EterLib vb.)
├── m2dev-server/           # Sunucu Çalışma Alanı (share, locale, conf, start/stop betikleri)
├── m2dev-client/           # İstemci Çalışma Alanı (assets, root, locale, launcher)
├── tools/                  # Geliştirme (tools/dev), CI, test, operasyon ve proto araçları
├── sql/                    # MariaDB migration'ları (sql/migrations)
├── _oyna.bat               # Tek tık: gerekiyorsa güncelle, sunucuyu aç, oyunu başlat
├── _durdur.bat             # Sunucu çekirdeklerini kapat
├── _durum.bat              # Neyin eksik/eski olduğunu göster (hiçbir şeyi değiştirmez)
└── README.md               # Bu dokümantasyon
```

---

## 🛠️ Kurulum ve Derleme Rehberi

### Gereksinimler
1. **İşletim Sistemi:** Windows 10/11 x64
2. **Derleyici:** Microsoft Visual Studio 2022 (MSVC v143 x64) + C++20
3. **Araçlar:** CMake 3.28+, Python 3.14 x64, Git LFS
4. **Veritabanı:** MariaDB 13.0 (Port 3306, `mt2` / `mt2@pw`)

### 1. Veritabanı Migrationlarını Çalıştırma
```sql
mysql -u mt2 -pmt2@pw < sql/migrations/001_level300.sql
mysql -u mt2 -pmt2@pw < sql/migrations/002_starmap.sql
mysql -u mt2 -pmt2@pw < sql/migrations/003_offline_shop.sql
```

### 2. Sunucuyu Derleme (`game.exe` & `db.exe`)
```powershell
cd m2dev-server-src
cmake -B build
cmake --build build --config Release
# Derlenen binary'ler m2dev-server/share/bin/ klasörüne kopyalanır
```

### 3. İstemciyi Derleme (`Metin2_Release.exe`)
```powershell
cd m2dev-client-src
cmake -B build
cmake --build build --config Release
# Derlenen Metin2_Release.exe m2dev-client/ klasörüne kopyalanır
```

### 4. Protoları ve Paketleri Derleme
```powershell
# Protoları DumpProto ile derleme ve dağıtma:
python tools/compile_and_distribute_protos.py

# İstemci paketlerini (.pck) oluşturma:
cd m2dev-client/assets
python pack.py root
python pack.py locale
```

---

## 🚀 Oyunu Başlatma

**`_oyna.bat`** dosyasına çift tıklayın. Araç (`tools/dev/m2dev.py oyna`) sırayla:

1. Tüm overhaul flag'leriyle derler; Ninja yalnız değişen dosyaları derler. Yalnız derlemek için: `python tools/dev/m2dev.py derle`.
2. Yeni binary'leri sunucuya ve istemciye kopyalar, değişen quest'leri derler, değişen istemci paketlerini yeniden paketler.
3. MariaDB'yi gerekirse açar. Eksik migration veya envanter dönüşümü varsa listeler, onay ister, yedek alır ve uygular.
4. Sunucuyu pencere açmadan başlatır ve db, auth, kanal 1 ve kanal 99 hazır olana kadar bekler.
5. Hazırsa oyunu açar. Değilse hangi çekirdeğin neden açılmadığını yazar ve durur.

Kapatmak için `_durdur.bat`. Hesap adı istemcide hatırlanır; şifre kaydedilmez.
