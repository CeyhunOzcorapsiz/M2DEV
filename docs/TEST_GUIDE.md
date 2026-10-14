# Toplu oyun içi test rehberi (Revizyon 03–11)

Bu rehber, 13–14 Ekim 2026'da eklenen sistemleri tek oturumda denemek içindir. Bütün yeni sistemler flag arkasındadır ve varsayılan olarak kapalıdır. Aşağıdaki derleme betiği hepsini açar.

## 1. Hazırlık: tek tık

Kodu çektikten sonra (`git pull`) ana klasörde **`_oyna.bat`** dosyasına çift tıkla. Sırayla şunları yapar:

1. Sunucuyu durdurur.
2. Tüm overhaul flag'leriyle derler; yalnız değişen dosyalar derlenir (Ninja, `build-overhaul/ninja-server` ve `ninja-client`). Hiçbir şey değişmediyse birkaç saniye sürer. Her yerde kullanılan bir başlık (ör. `char.h`) değiştiyse ona bağlı dosyalar derlenir; ortak başlıklar önceden derlenmiştir (PCH). İlk derleme bir kez tam yapılır.
3. Yeni `game.exe` ve `db.exe` dosyalarını `share/bin` altına kopyalar ve kanal klasörlerini yeniden kurar (`install.py`). `Metin2_Release.exe` dosyasını istemciye kopyalar.
4. Değişen quest'leri derler.
5. Değişen istemci klasörlerini paketler: `root`, `uiscript`, `locale`, `ETC`, `icon`, `item`.
6. MariaDB'yi gerekirse açar ve eksik migration'ları şemaya bakarak bulur. Listeyi gösterir, onay ister, `C:\m2dev-yedek` klasörüne yedek alır (son 3 yedek tutulur) ve migration'ları sırayla uygular. İlk hatada durur.
7. DB envanteri 2 sayfadaysa (008 kurulumda böyle bırakır), onay ister ve yedekten sonra `m2dev_set_inventory_pages(4)` ile 4 sayfaya çevirir. Kemer bölgesindeki eşyalar yeni yerine taşınır; dönüşüm tek transaction'da yapılır.
8. Sunucuyu pencere açmadan başlatır ve db, auth, kanal 1 ve kanal 99 portları açılana kadar bekler. db'nin bir çekirdeği reddettiği satırları da kontrol eder.
9. Her şey hazırsa oyunu açar. Değilse hangi çekirdeğin açılmadığını ve syserr'deki son satırlarını yazar, sunucuyu kapatır ve durur.

- **`_durdur.bat`** sunucu çekirdeklerini kapatır. MariaDB açık kalır.
- **`_durum.bat`** hiçbir şeyi değiştirmeden neyin eksik veya eski olduğunu gösterir.
- Migration 013, ejderha taşlarını kalıcı olarak Mühür Tozu'na çevirir. Eski satırlar `retired_ds_item` tablosunda arşivlenir; yedek de bu yüzden zorunludur.
- `tools/ci/check_migrations.py` yalnız boş test instance'ı içindir; baseline'ları DROP eder. 3306'da çalıştırma.

## 2. Test item'ları (GM)

| Ne | Komut |
|---|---|
| Mühür Tozu | `/i 59000 200` |
| Kendi ekolünün çekirdeği | `/i 205000+ekol*10` (ör. Kızıl Tempo çekirdeği `/i 205000`) |
| Kendi ekolünün destekleri | `/i 205001` … `205005` |
| Yeminler | `/i 205200` … `205210` (205208–205210 Ağır) |
| Yoldaş rolü | `/i 205300` … `205303` |
| Damga Taslakları | Güç `/i 205500`, Ritim `205501`, Alan `205502`, Odak `205503` |
| Hüner Mürekkebi | `/i 205510` |
| Ustalık Yazıtı | `/i 205520` |

Ekol numaraları: savaşçı 0–3, ninja 4–7, sura 8–11, şaman 12–15. Her alt sınıfın 2 ekolü vardır.

## 3. Tuşlar

| Tuş | Pencere |
|---|---|
| **U** | Mühür Kasası: tak/çıkar, besle, arındır, kilitle, dizilimler |
| **Y** | Hüner Damgaları |
| **K** | Rota Sözleşmeleri (içinde **Başarımlar** düğmesi) |
| **U** → Hatıralar paneli | Hatıralar (boss koleksiyonu) |
| **P** | Efsun İnceltme |
| Pazar (F11) | Arama satırında **Gecmis**: 7/30 gün medyan fiyat |
| Envanter | "Sırala ve birleştir" düğmesi |
| HUD (otomatik) | Mühür motoru kaynağı ve yeminler (ekranın altı); zindan aşama hedefi (ekranın üstü) |

## 4. Kontrol listesi

Her maddenin ayrıntılı listesi ilgili `docs/reference/*.md` dosyasının "Açık canlı testler" bölümündedir.

- [ ] **Giriş ekranı:** solda yarı saydam panel; sunucu çipi ve "Değiştir" düğmesi; "Göster/Gizle" ile şifre görünürlüğü değişir; "Kullanıcı adımı hatırla" kapatılırsa `config/account.cfg` silinir. Şifre hiçbir zaman dosyaya yazılmaz. 800×600 ve 1920×1080'de taşma olmamalı; Enter giriş yapar, Tab alan değiştirir.
- [ ] **Envanter ve depolar:** 4 sayfa; sıralama; Malzeme ve Hesap deposu; relog ve kanal değişimi (`INVENTORY_SORT.md`, `MAILBOX.md`).
- [ ] **Posta Kutusu:** dolu çantada ödül postaya gelmeli; tek seferlik alım (`MAILBOX.md`).
- [ ] **Mühür Kasası:** sınıf kuralları, tek çekirdek, tek Ağır Yemin, besleme +0→+5, arındırma, kilit, 3 dizilim (`SEAL_VAULT.md`).
- [ ] **Mühür motoru:** her ekolün çekirdeği kuklada. Tempo'da Üç Yönlü'ye pencerede tekrar bas; Rüzgâr halkasını yakala; Fay çizgisini patlat … (`EMBLEM_ENGINE.md`).
- [ ] **Yeminler:** Ahenk, Ölçü, Tek Nefes (iksir içince 60 sn kefaret), Kusursuz; partide Kardeşlik ve Siper Bağı.
- [ ] **Hüner Damgaları:** bas, değiştir (mürekkep, yang, toz iadesi); Kan Bedeli %20 HP tabanı (`SKILL_MARKS.md`).
- [ ] **Ustalık Yazıtı:** hasarın artması; ikinci kez reddedilmesi.
- [ ] **Yükseltme (Zanaat Rotası):** başarısızlıkta eşya kalmalı; İlerleme Puanı 100'de garanti (`CRAFT_ROUTE.md`).
- [ ] **Rota Sözleşmeleri:** teklif relog ile değişmemeli; ilerleme; ödül (`CONTRACTS.md`).
- [ ] **Ganimet:** yang otomatik; malzeme ve mühür doğrudan çantaya; dolu çantada yere düşmeli (`BASE_LOOT.md`).
- [ ] **Yoldaş rolü:** pet çağırıp Yoldaş mührü tak; Muhafız kalkanı, Avcı vuruşu, Toplayıcı menzili (`EMBLEM_ENGINE.md`).
- [ ] **Efsun inceltme:** aralık, düşük sonuçta eski değer, 10 bütçe (`ATTR_REFINE.md`).
- [ ] **Pazar fiyat geçmişi:** sat-al sonrası Geçmiş medyanı (`MARKET_HISTORY.md`).
- [ ] **Bağırma:** aynı ilan 2 dk içinde reddedilmeli.
- [ ] **Maymun Zindanı:** girişte HUD'da boss hedefi ve 20 dk sayacı.
- [ ] **Hatıralar:** boss kes → Hatıra açılmalı (hesap geneli); 4 yuvaya tak; bonuslar karakter penceresinde görünmeli (`MEMORIES.md`).
- [ ] **Zorluk:** Alev/Kar/Katakomb/Kule/Maymun giriş NPC'sinde "Zindan zorlugu" → Usta seç, sonra gir. Zindan duyurusu görünmeli; canavarlar daha sert vurmalı ve daha geç ölmeli; boss Hatırası Usta kademesine yükselmeli. Grup üyesi seçim yapamamalı.
- [ ] **Başarımlar:** sayaçlar artmalı, ödül bir kez alınmalı (`ACHIEVEMENTS.md`).
- [ ] **Düşmeler (K27):** metin taşından toz, boss'tan kendi alt sınıf mührü, yemin ve taslak düşmeli.
- [ ] **Çatapat efektleri:** alt sınıf, ekol, damga ve kritik katmanları; efekt yağmuru olmamalı (`COMBAT_VFX.md`).
- [ ] **Zindan HUD'u:** Alev/Kar/Katakomb/Kule boss aşamasında ekranın üstünde boss hedefi ve süre (`DUNGEON_FLOW.md`).
- [ ] **Pencere ve ayarlar:** boyutlandırma, yeniden bağlanma, kanal değişimi, TR/EN.
- [ ] **syserr:** her senaryodan sonra yeni hata olmamalı. Kontrol için `python tools/ops/m2ops.py health --syserr <yol>`.

Hata bulursan ilgili PR veya issue'ya yaz. Ekran görüntüsü ve `syserr` satırı çok yardımcı olur.
