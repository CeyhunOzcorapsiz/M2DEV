# Toplu oyun içi test rehberi (Revizyon 03–11)

Bu rehber, 13–14 Ekim 2026'da eklenen sistemleri tek oturumda denemek içindir. Bütün yeni sistemler flag arkasındadır ve varsayılan olarak kapalıdır. Aşağıdaki derleme betiği hepsini açar.

## 1. Yedek al (zorunlu)

Migration 013, ejderha taşlarını kalıcı olarak Mühür Tozu'na çevirir. Eski satırlar `retired_ds_item` tablosunda arşivlenir. Önce yedek al:

```bash
python tools/ops/m2ops.py --port 3306 backup --out D:/m2dev-backup --keep 5
```

## 2. Migration'lar

`sql/migrations/` içindeki dosyaları, geliştirme DB'sine **eksik olanlardan başlayarak sırayla** uygula: 008 envanter, 009–011 depolar, 012 posta, 013 DS→toz, 014 damgalar, 015 fiyat geçmişi, 016 efsun inceltme bütçesi, 017 Hatıralar.

- Kopyaları `m2dev-server/sql/` altında da var.
- Önce boş bir test instance'ında denemek için: `python tools/ci/check_migrations.py --port 33317 ...`
- **Üretim veya 3306 DB'sinde `check_migrations.py` çalıştırma**: bu betik baseline'ları DROP eder.

## 3. Derle ve kopyala

```bash
powershell -ExecutionPolicy Bypass -File tools/dev/build_overhaul.ps1
```

- `build-overhaul/server/bin/Release/game.exe` ve `db.exe` → `m2dev-server/share/bin/`
- `build-overhaul/client/bin/Release/Metin2_Release.exe` → `m2dev-client/`
- `m2dev-client/assets` değiştiyse istemci paketlerini her zamanki gibi yeniden paketle (PackMaker).

## 4. Test item'ları (GM)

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

## 5. Tuşlar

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

## 6. Kontrol listesi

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
