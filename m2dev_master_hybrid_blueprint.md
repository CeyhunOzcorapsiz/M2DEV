> Yerine geçti: güncel ve yetkili plan [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md). Bu dosya tarihsel referanstır.

# M2DEV — Nihor × Celestial × Origins2 Hibrit Sunucu Master Planı

## 1. Vizyon ve Mimari Temel
M2DEV, modern C++20 ile derlenen, x64 mimarisine taşınmış, 40k temiz d1str4ught tabanına dayanır.
- **Temel Felsefe:** Nihor2'nin temiz, kararlı oldschool hissi + Celestial World 2.0'ın yüksek seviye eşyaları/haritaları + Origins2'nin modern QoL ve oyun içi sistemleri.
- **Post-300 İlerleme Devrimi:** Celestial'in sonsuz ve dengesiz "300 + 2000 Paragon + 25 Prestige" grind'ı yerine, tavanı belirli, stratejik seçim zorunluluğu olan ve build çeşitliliği sunan **Yıldız Haritası (Constellation Tree)**.
- **Origins2 Referans Katmanı:** Kapalı devre kilitli kodlar yerine, kullanıcı izniyle ayıklanan veri/proto/denge referanslarıyla (`tools/origins_unpacker/`) sistemler sıfırdan modern C++20 ve Python 3 ile inşa edilir.

---

## 2. Mevcut Tamamlanan Durum (Baseline)
- [x] **MariaDB 13.0 Daemon:** Port 3306'da aktif, `account`, `player`, `common`, `log` şemaları kurulu, `admin`/`1234` hesabı hazır.
- [x] **Sunucu Çekirdeği:** `db.exe` (9000), `game_auth.exe` (11000), `channel1_core1.exe` (11011) sorunsuz çalışıyor.
- [x] **İstemci (Client):** 64-bit C++20 `Metin2.exe` / `Metin2_Release.exe`, otomatik `.pck` arşivleme sistemi aktif.
- [x] **Celestial World İçerikleri:**
  - 138 adet Celestial silahı ve efektleri.
  - 5., 6., 7. Zırhlar, Hwang ve Zin zırhları (tüm sınıflar için MSM eşlemeleri tamamlandı).
  - +5 ve +6 taş yükseltmeleri (`refine_proto` 501 & 502).
  - 2 Adet Celestial Haritası: Zombi Kulesi (`metin2_map_zombietower`, index 360) ve 140 Farm Haritası (`hightlevel_farm_map`, index 361).
  - Zombi Sandığı (`51081`) ve Zombi Kanı (`85119`) düşme tabloları hem istemci hem sunucuda eşitlendi.
- [x] **Hızlı Başlatıcılar:** `_start_server.bat`, `_stop_server.bat`, `_start_client.bat`.

---

## 3. Yol Haritası ve Fazlar

### FAZ 0 — Git Baseline & Origins Referans Çıkarıcı
1. **Git Baseline:**
   - 4 alt repoda (`m2dev-server-src`, `m2dev-client-src`, `m2dev-server`, `m2dev-client`) mevcut çalışan Lv250/Celestial durumunu commit et.
   - Her birinde `feature/hybrid-core` branch'i aç.
   - `.gitignore` dosyalarında `build/`, `*.pck`, `*.pyc` kurallarını doğrula.
2. **Origins Referans Çıkarıcı Aracı (`tools/origins_unpacker/`):**
   - `unpack.py`: 32B header (count, index_size, iv) → index AES-256-CTR çöz → 49B kayıtlar → flag=1 ise entry_iv ile AES-CTR → LZ4 block decompress. Hash→isim eşlemesi yoksa `<hash>.bin` + dosya türü tespiti (magic bytes: DDS, GR2, TXT, XML, PNG, MP3).
   - `proto.py`: CLZ/MCOZ → XTEA (32 tur, delta 0x61c88647, KEY_ITEM/KEY_MOB) → ilk 4B atla → LZO decompress. 17.478 item ve 3.930 mob kaydını CSV/txt'ye dök.
   - Çıktı klasörü: `Origins_extracted/` (Referans, denge değerleri, wiki ve drop analizleri için).

---

### FAZ 1 — Seviye 300 Altyapısı (16-bit WORD Seviye Dönüşümü)
1. **1-Byte Seviye Sınırını Kırma (Byte -> uint16_t/WORD):**
   - `common/tables.h`: `TSimplePlayer::byLevel`, `SPlayerTable::level`, parti/lonca üye paketleri `uint16_t` yap.
   - `game/char.h`: `CHARACTER_POINT::level`, `SetLevel`, `party.h`, `guild.h`, `log.h` `uint16_t` / `WORD`.
   - İstemci `UserInterface/Packet.h`: `TSimplePlayerInformation::byLevel`, guild member packetleri `WORD`.
   - İstemci `PythonNetworkStreamPhaseLoading.cpp:179`, `PhaseGame.cpp:1174` paket okumalarını güncelle.
2. **Veritabanı Şeması:**
   - `sql/migrations/001_level300.sql`:
     - `ALTER TABLE player.player MODIFY level SMALLINT UNSIGNED NOT NULL DEFAULT 1;`
     - `ALTER TABLE player.player MODIFY exp INT UNSIGNED NOT NULL DEFAULT 0;`
     - `player_deleted` ve `log.levellog` aynı şekilde güncellenir.
3. **Sabitler ve Tablolar:**
   - `common/length.h`: `PLAYER_MAX_LEVEL_CONST = 300`, `PLAYER_EXP_TABLE_MAX = 300`.
   - `game.txt`: `MAX_LEVEL: 300`.
   - `constants.cpp`: 4 dizi 301 elemana genişletilir (`exp_table_common`, `exp_table_newcibn`, `party_exp_distribute_table`, `aiExpLossPercents`) + `static_assert`. Exp değerleri ≤ 4.294.967.295 (DWORD).
4. **Stat Puanı Sınırı:**
   - `MAX_STAT 90` (`cmd_general.cpp:643`) → 4×90 = 360 stat puanına ulaşıldığında (`char.cpp` POINT_LEVEL_STEP ~3240, `ResetPoint` 6035, `questlua_pc.cpp:866`) stat puanı vermeyi kes.
5. **Mob EXP Farkı:**
   - `char_battle.cpp` `GiveExp` içinde mob exp farkı `MIN(level, 255)` ile kelepçelenir (mob seviyesi taşması engellenir).

---

### FAZ 2 — Yıldız Haritası Sistemi (Özgün Post-300 İlerleme)
1. **Oyun Tasarımı:**
   - **Ustalık Seviyesi (1–150):** Yalnızca Lv 300'de açılır. Lv 300'e ulaşıldığında kazanılan tüm EXP ustalık barına akar. Her seviye = 1 Yıldız Puanı, her 25 seviyede +2 bonus (toplam 162 puan).
   - **4 Takımyıldız (~160 düğüm toplamı, puan hepsine yetmez → Karakter Rolü Seçimi Zorunlu):**
     - *Kılıç (Saldırı):* Saldırı Değeri, Büyülü Saldırı, Kritik, Delici.
     - *Kalkan (Savunma):* Max HP, Büyü/Kılıç/Bıçak/Çiftel Savunması, Bloklama.
     - *Avcı (PVE / Farm):* Canavarlara, Metinlere ve Patronlara karşı güç.
     - *Talih (Ekonomi):* Yang düşürme, Eşya düşürme şansı, Ustalık EXP bonusu.
   - **Düğüm Kademeleri:** Küçük düğümler (1 Puan), Büyük düğümler (3 Puan), **Anahtar Taşlar (Keystone - 5 Puan):** Birbirini dışlayan güçlü takaslar (örn: "+%12 Kritik Hasar, -%6 Max HP").
   - **Build Slotları & Sıfırlama:** 3 farklı hazır build kaydetme/yükleme slotu. İlk 3 sıfırlama ücretsiz, sonrası "Yıldız Tozu" nesnesiyle.
2. **Teknik Mimari:**
   - Flag: `ENABLE_STARMAP_SYSTEM` (`service.h` + `Locale_inc.h`).
   - Veri Formatı: `share/locale/english/starmap.txt` (`CGroupTextParseTreeLoader` ile yüklenir). İstemci için `tools/gen_starmap_client.py` -> `root/starmapdata.py`.
   - `game/starmap.{h,cpp}`: `CStarMapManager`.
   - DB & Protokol: `TPlayerTable` içinde `mastery_level`, `mastery_exp`, `starmap_nodes[32]` bitset, `starmap_builds[3][32]`, `starmap_respec`.
   - `CHARACTER::PointChange` içinde `POINT_EXP` max level'da `StarMap_GainExp`'e yönlendirilir.
   - Bonus Hesaplama: `ComputePoints` içinde cache'li apply dizisinden doğrudan uygulanır.
   - Paketler: `CG::STARMAP (0x0D01)`, `GC::STARMAP (0x0D10)`. İstemcide `PythonStarMap.{h,cpp}`.
   - UI: Modern `uistarmap.py` arayüzü (önkoşul bağlantı çizgileri, parlayan aktif düğümler, ustalık barı).

---

### FAZ 3 — Modern QoL Paketi
1. **Sunucu Tabanlı Switchbot (`ENABLE_SERVER_SWITCHBOT`):**
   - Efsun atma döngüsü istemcide değil sunucuda (`TryChangeAttribute`, 300-500ms event) koşar.
   - Efsun atılırken eşya kilitlenir (ticaret, satış, depolama, yere atma engellenir). Hedef efsunda otomatik durur.
   - İstemci `cw_switchbot.py` bu sunucu paketlerine bağlanır.
2. **Loot Filter (Eşya Filtresi - `ENABLE_LOOT_FILTER`):**
   - İstemci tarafında `PythonPlayerInput.cpp` / `PythonItem.cpp` katmanında vnum, tip ve + basma derecesine göre toplama/gösterme kontrolü.
3. **Discord Rich Presence (`ENABLE_DISCORD_RPC`):**
   - İstemciye `discord_game_sdk` entegrasyonu; Discord profilinde sunucu adı, karakter adı, seviye ve harita gösterimi.
4. **Zindan Bilgi & Takip Sistemi (Dungeon Info):**
   - 26 zindanın bekleme süreleri, giriş bileti ve doğrudan ışınlanma arayüzü.
5. **Gelişmiş Biyolog Sistemi:**
   - Pencere üzerinden uzaktan teslimat ve kalan süre takibi.

---

### FAZ 4 — Battle Pass & Görev Sistemi (`ENABLE_BATTLEPASS`)
- Config: `share/locale/english/battlepass.txt` (Aylık/sezonluk görevler, günlük/haftalık hedefler, Ücretsiz ve Premium ödül havuzları).
- Sunucu Motoru: `game/battlepass.{h,cpp}`. İlerleme kanal değişimine dayanıklı quest flag'lerinde (`bp.s<sezon>.m<id>`).
- C++ Hook'lar: Mob/metin kesimi (`Reward`), artı basma (`DoRefine`), balık tutma, aktif oyun süresi.
- UI: `uibattlepass.py` modern arayüzü.

---

### FAZ 5 — Çevrimdışı Pazar (Offline Shop) ve Pazar Arama
- **Tek Merkezli Mimari (DB Core):**
  - Yarış durumlarını (race conditions), eşya kopyalamayı ve kanal arası senkronizasyon hatalarını önlemek için pazarlar ve ilanlar DB core üzerinden yönetilir.
  - Tablolar: `offline_shop`, `offline_shop_item` (`INDEX(vnum)`).
  - İlan ekleme / kaldırma / satın alma işlemleri thread-safe DB ACK akışıyla yürütülür.
- **Pazar Arama:**
  - DB Core üzerinde çalışan vnum -> ilan multimap yapısı ile milisaniyelik anlık arama (sayfa başı 50 sonuç).
- UI: `uiofflineshop.py`, `uishopsearch.py`.

---

### FAZ 6 — Lv 250–300 İçerik & Haritalar
- Celestial ve Origins referans protolarıyla Lv 250–300 bölgesi eşyaları, zırhları ve takıları.
- Haritalar: `hightlevel_farm_map`, `Outdoor140Map`, Zombi Kulesi ve Lv 250+ farm bölgeleri.
- **Metin Zinciri Sistemi:** Metin kesildiğinde %X ihtimalle anında yerine bir sonraki kademe metin taşının belirmesi.

---

## 4. Doğrulama ve Test Döngüsü
Her faz tamamlandığında:
1. `cmake --build m2dev-server-src/build --config Release`
2. `cmake --build m2dev-client-src/build --config Release`
3. `python tools/compile_and_distribute_protos.py` & `python pack.py root`
4. SQL migration doğrulamaları.
5. Sunucu ve İstemci başlatılarak test senaryolarının işletilmesi (GM 300 seviye atlama, relogda seviye/exp koruma, Yıldız Haritası düğüm açma/respec, switchbot kilit testi).
