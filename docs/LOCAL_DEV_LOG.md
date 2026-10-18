# M2DEV — Yerel Geliştirme ve Değişiklik Günlüğü (Local Dev Log)

> [!NOTE]
> Bu dosya, GitHub Actions kota kısıtlaması nedeniyle uzak depoya (remote) PR açılmadan veya push edilmeden **tamamı yerel dallarda geliştirilen, derlenen ve test edilen** revizyonların eksiksiz teknik dökümüdür.

---

## 📌 Kayıt 1: B4 & B5 — Okunabilirlik ve Kamera (GFX-04 & DÜNYA-03)

- **Tarih:** 17 Ekim 2026, 23:15
- **Yerel Dal (Branch):** `codex/gfx-readability-camera`
- **Yerel Commit:** `05236503` (`feat(gfx): boss telegraphs, effect priority, K16 damage aggregation, and extended camera zoom (GFX-04, DÜNYA-03)`)
- **Durum:** ✅ Yerel MSVC 2022 derlendi (0 hata), Python UI testleri geçti (0 hata). PR açılmadı, push yapılmadı.

### 1. Boss Saldırı Uyarıları (Telegraph Decals — GFX-04)
- **Doğrudan D3D9 Zemin Projeksiyonu:** `CPythonTelegraph` singleton motoru eklendi ([PythonTelegraph.h](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonTelegraph.h), [PythonTelegraph.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonTelegraph.cpp)).
- **Desteklenen Geometriler:**
  - `TYPE_CIRCLE`: Radyal dairesel alan etkili saldırılar (`AddCircleTelegraph`).
  - `TYPE_CONE`: Ön koni biçimli saldırı süpürmeleri (`AddConeTelegraph`).
  - `TYPE_RECTANGLE`: Düz hat / çizgi biçimli saldırı hücumları (`AddRectTelegraph`).
- **Görsel Dinamikler:**
  - 0.0'dan 1.0'a doğru genişleyen dolum katmanı (`fProgress = (dwCurTime - tele.dwStartTime) / tele.dwDurationMs`).
  - Sinüs dalgalı nabız atan sınır çizgisi (outline ring).
  - Yükseklik haritası sorgusu (`CPythonBackground::Instance().GetHeight(x, y) + 3.0f`) ile tepe ve engebeli arazilerde z-fighting engellemesi.
- **Python Kancaları:** `chrmgr.AddTelegraphCircle`, `chrmgr.AddTelegraphCone`, `chrmgr.AddTelegraphRect`, `chrmgr.RemoveTelegraph`, `chrmgr.ClearTelegraphs`.
- **GFX-04 Değişmezi:** Efekt bütçelerinden veya kalabalık budamasından asla etkilenmez; her koşulda çizilir.

### 2. Efekt Öncelik Hiyerarşisi (Effect Priority)
- **Kural Sırası:** `Telegraph > Kendi Karakteri > Parti Üyeleri > Diğer Oyuncular / Moblar`.
- `CActorInstance` sınıfına `ms_iOtherPlayerEffectLevel`, `m_isPartyMember`, `SetPartyMember()`, `IsPartyMember()`, `IsMain()` eklendi ([ActorInstance.h](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/GameLib/ActorInstance.h), [ActorInstance.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/GameLib/ActorInstance.cpp)).
- `AttachEffectByID` ve `ProcessMotionEventEffectEvent` fonksiyonlarında diğer oyuncuların efektleri düzey ayarına göre filtrelendi ([ActorInstanceAttach.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/GameLib/ActorInstanceAttach.cpp), [ActorInstanceMotionEvent.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/GameLib/ActorInstanceMotionEvent.cpp)).
- `CPythonSystem` yapılandırmasına `OTHER_EFFECT_LEVEL` eklendi (`0: Tümü`, `1: Parti & Kendi`, `2: Yalnızca Kendi`).

### 3. Hasar Sayısı Birleştirme (K16 Damage Aggregation & Styles)
- **100 ms Penceresi:** Aynı hedefe 100 ms aralıkla gelen hasarlar `m_DamageQueue.back().damage += damage` ve `m_DamageQueue.back().flag |= flag` ile birleştirilir ([InstanceBaseEffect.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/InstanceBaseEffect.cpp)).
- **Kritik Pop-up:** Kritik hasar aldığında `EFFECT_DAMAGE_CRITICAL` görseli tetiklenir.
- **4 Hasar Stili:** `0: Klasik`, `1: Birleşik (K16)`, `2: Yalnızca Kritik`, `3: Gizli`.
- `DAMAGE_STYLE` ayarı `metin2.cfg` içine kalıcı olarak kaydedilir/yüklenir.

### 4. Genişletilmiş Kamera ve Boss Çerçeveleme (DÜNYA-03)
- `CAMERA_MAX_DISTANCE_LONG` sabiti 3500.0'dan **4200.0** birime yükseltildi ([constinfo.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/constinfo.py)).
- **Boss Çerçeveleme (Boss Framing):** [PythonApplicationCamera.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonApplicationCamera.cpp) içinde hedefte boss veya yüksek boylu mob (`bRank >= 4` veya `height > 250`) varsa kamera hedef yüksekliği otomatik olarak +180 birime kadar yumuşakça (`lerp`) kaydırılır.

### 5. Ayarlar Arayüzü Entegrasyonu
- [uimodernsettings.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uimodernsettings.py) Oyun paneline `Hasar stili` (Klasik / Birleşik / Kritik / Gizli) ve `Diğer efekt` (Tümü / Parti / Kendi) eklendi.
- Arama kataloğuna "hasar stili agregasyon k16" ve "efekt öncelik telegraph parti kendi" anahtarları kaydedildi.

### Değişen / Eklenen Dosyalar
- `m2dev-client-src/CMakeLists.txt`
- `m2dev-client-src/src/GameLib/ActorInstance.cpp`
- `m2dev-client-src/src/GameLib/ActorInstance.h`
- `m2dev-client-src/src/GameLib/ActorInstanceAttach.cpp`
- `m2dev-client-src/src/GameLib/ActorInstanceMotionEvent.cpp`
- `m2dev-client-src/src/UserInterface/InstanceBase.cpp`
- `m2dev-client-src/src/UserInterface/InstanceBase.h`
- `m2dev-client-src/src/UserInterface/InstanceBaseEffect.cpp`
- `m2dev-client-src/src/UserInterface/Locale_inc.h`
- `m2dev-client-src/src/UserInterface/PythonApplication.cpp`
- `m2dev-client-src/src/UserInterface/PythonApplication.h`
- `m2dev-client-src/src/UserInterface/PythonApplicationCamera.cpp`
- `m2dev-client-src/src/UserInterface/PythonCharacterManagerModule.cpp`
- `m2dev-client-src/src/UserInterface/PythonSystem.cpp`
- `m2dev-client-src/src/UserInterface/PythonSystem.h`
- `m2dev-client-src/src/UserInterface/PythonSystemModule.cpp`
- `m2dev-client-src/src/UserInterface/PythonTelegraph.cpp` *(Yeni)*
- `m2dev-client-src/src/UserInterface/PythonTelegraph.h` *(Yeni)*
- `m2dev-client/assets/root/constinfo.py`
- `m2dev-client/assets/root/uimodernsettings.py`

---

## 📌 Kayıt 2: C1 & D4 — Seviye Yolculuğu 1→300, Keşif Haritası (F5) ve Başlangıç Sandığı

- **Tarih:** 17 Ekim 2026, 23:45
- **Yerel Dal (Branch):** `codex/content-discovery-starter`
- **Durum:** ✅ Yerel MSVC 2022 derlendi (0 hata), Python syntax ve UI testleri geçti (0 hata). GitHub Actions kota kısıtlaması nedeniyle PR açılmadı, uzak depoya push edilmedi.

### 1. F5 Keşif Haritası ve Hızlı Işınlanma Arayüzü (D4.1, C1)
- **Modern Glassmorphism Tasarımı:** `uiexplorationmap.py` ([uiexplorationmap.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiexplorationmap.py)) eklendi.
- **5 Kategori Sekmesi:**
  - `Şehirler (Towns)`: 1. Köyler, 2. Köyler, Lonca Bölgeleri.
  - `Seviye Haritaları (Level 1-300)`: 1-30 Köyler, 30-50 Vadi, 40-60 Çöl & Tapınak, 50-70 Sohan, 60-75 Doyyumhwan, 65-75 Hayalet Orman, 75-85 Kızıl Orman, 75-95 Sürgün 1 & 2, 90-120 Ejderha Burnu & Gautama & Nefrit, 105-300 Yüksek Seviye Paragon Haritası.
  - `Farm Alanları (Farming)`: Dolunay/KDP farmı, Metin & Ruh Taşı farmı, Efsun & Kutsama farmı.
  - `Zindanlar (Dungeons)`: Şeytan Kulesi, Örümcek Zindanı 2 & 3, Şeytan Katakombu, Beran-Setaou Kristal Oda.
  - `Özel Alanlar (Special Zones)`: Dev Test Laboratuvarı, OX Yarışma Alanı.
- **Dinamik Canlı Arama:** Harita adı, canavar adı, ganimet veya seviye aralığı yazıldığında anlık filtreleme.
- **Ayrıntılı Kart Paneli:** Seçilen haritanın seviye önerisi, uygunluk rozeti (yeşil `Giriş Uygun` / kırmızı `Seviye Yetersiz`), bölge canavarları/bossları, anahtar ganimetler ve taktiksel ipuçları.
- **Yetkili Sunucu Doğrulamalı Işınlanma:** `net.SendChatPacket("/discovery_warp <id>")` ile doğrudan ışınlanma.
- **Kısayol ve Sistem Merkezi Entegrasyonu:**
  - `F5`: Keşif Haritası (Exploration Map) penceresini açar/kapatır.
  - `Shift + F5`: Efsun Botu (Switchbot) penceresini açar (ayrıca envanterdeki `BOT` butonu ve Sistem Hub üzerinden de erişilebilir).
  - [systemhubmodel.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/systemhubmodel.py) içine `exploration` girdisi kaydedildi.
  - [interfacemodule.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/interfacemodule.py) içerisine `ToggleExplorationMapWindow()` eklendi.

### 2. Sunucu Güvenli Işınlanma Komutu (`do_discovery_warp`)
- [cmd_general.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-server-src/src/game/cmd_general.cpp) içinde `ACMD(do_discovery_warp)` eklendi; [cmd.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-server-src/src/game/cmd.cpp) içine tescil edildi.
- **Güvenlik Doğrulamaları:**
  - Karakter ölü (`IsDead()`) veya izleyici modundaysa (`IsObserverMode()`) reddedilir.
  - Zindan içerisindeyse (`GetDungeon()`) zindandan dışarıya kontrolsüz kaçış engellenir.
  - Seviye kontrolü (`ch->GetLevel() < pZone->min_level`) sunucuda yetkili olarak yapılır; seviyesi yetmeyen oyuncu ışınlanamaz.
  - 5 saniyelik ışınlanma bekleme süresi (`discovery_warp.cooldown` quest flag) ile paket taşması (spam) engellenir.
  - Krallığa göre (Shinsoo / Chunjo / Jinno) doğru spawn noktalarına yönlendirilir.

### 3. Başlangıç ve Çırak Sandığı Gelişimi (50187..50196)
- [give_basic_weapon_new.quest](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-server/share/locale/english/quest/give_basic_weapon_new.quest) güncellendi: Yeni oluşturulan her karaktere ilk girişte `50187` (Çırak Sandığı I) verildi.
- [special_item_group.txt](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-server/share/locale/english/special_item_group.txt) içinde 50187..50196 sandıkları modern PvE standartlarına göre güncellendi:
  - **Lv 1 (50187):** Çırak Sandığı II, Güneş Özütü (S), Ay Özütü (S), 200x Cesaret Pelerini, Tecrübe Yüzüğü, 20x Yeşil/Mor İksir.
  - **Lv 10 (50188):** Çırak Sandığı III, 20x Efsun Nesnesi, 10x Arttırma Kağıdı, Ejderha Tanrı iksirleri.
  - **Lv 20 (50189):** Uzman Sandığı I, 25x Efsun Nesnesi, 15x Arttırma Kağıdı, 200x Cesaret Pelerini, 5x Kutsama Kağıdı.
  - **Lv 30 (50190):** Uzman Sandığı II, 30x Efsun Nesnesi, 15x Arttırma Kağıdı, 10x Kutsama Kağıdı, Tecrübe Yüzüğü, Kritik/Delici İsabet.
  - **Lv 40 (50191):** Uzman Sandığı III, 35x Efsun, 20x Arttırma, 15x Kutsama Kağıdı, Liderin Kitabı.
  - **Lv 50 (50192):** Usta Sandığı I, 40x Efsun, 20x Arttırma, 20x Kutsama Kağıdı, 2x Büyülü Metal.
  - **Lv 60 (50193):** Usta Sandığı II, 50x Efsun, 25x Arttırma, 25x Kutsama Kağıdı, 3x Büyülü Metal, Tecrübe Yüzüğü.
  - **Lv 70 (50194):** Usta Sandığı III, 60x Efsun, 30x Arttırma, 5x Büyülü Metal, 3x Kıvrık Anahtar.
  - **Lv 80 (50195):** Büyük Usta Sandığı, 80x Efsun, 40x Arttırma, 7x Büyülü Metal, Tecrübe Yüzüğü.
  - **Lv 90 (50196):** 100x Efsun, 50x Arttırma, 10x Büyülü Metal, 20'şer Ejderha Tanrı Yaşam/Saldırı/Savunma.

### 4. Seviye Yolculuğu Simülatörü ve Kalibrasyon Aracı (`tools/exp_curve.py`)
- [tools/exp_curve.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/tools/exp_curve.py) geliştirildi.
- `constants.cpp` içerisindeki 301 seviyelik `exp_table_common` tablosunu otomatik çözümler.
- 7 seviye bandında canavar yoğunluğunu, kesim hızlarını ve EXP getirilerini modeller.
- `--rate` ve `--calibrate` argümanlarıyla sunucu EXP çarpanını hesaplar.
- **Doğrulama Sonucu:** x8.5 çarpan ve Tecrübe Yüzüğü ile Seviye 1→120 tamamlanma süresi **75.0 dakika** (60-90 dk hedef aralığında) olarak teyit edildi.

### Değişen / Eklenen Dosyalar
- `docs/LOCAL_DEV_LOG.md`
- `m2dev-client/assets/root/game.py`
- `m2dev-client/assets/root/interfacemodule.py`
- `m2dev-client/assets/root/systemhubmodel.py`
- `m2dev-client/assets/root/uiexplorationmap.py` *(Yeni)*
- `m2dev-server-src/src/game/cmd.cpp`
- `m2dev-server-src/src/game/cmd_general.cpp`
- `m2dev-server/share/locale/english/quest/give_basic_weapon_new.quest`
- `m2dev-server/share/locale/english/special_item_group.txt`
- `tools/exp_curve.py` *(Yeni)*

---

## 📌 Kayıt 3: D3 — Karakter Araçları: DPS Ölçer (D3.2), Ölüm Analizi (D3.3) & Build Profilleri (D3.1)

- **Tarih:** 18 Ekim 2026, 00:20
- **Yerel Dal (Branch):** `codex/char-tools-dps-profiles`
- **Durum:** ✅ Yerel MSVC 2022 derlendi (0 hata), Metin2_Release.exe oluşturuldu ve dağıtıldı, Python syntax ve modern UI testleri geçti (0 hata). GitHub Actions kota kısıtlaması nedeniyle PR açılmadı, uzak depoya push edilmedi.

### 1. C++ Savaş Takip Motoru (`CPythonCombatTracker`)
- **Singleton Mimari:** [PythonCombatTracker.h](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonCombatTracker.h) ve [PythonCombatTracker.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonCombatTracker.cpp) eklendi.
- [Locale_inc.h](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/Locale_inc.h) içinde `#define ENABLE_COMBAT_TRACKER` tanımlandı.
- **Ağ ve Olay Kancaları:** [PythonNetworkStreamPhaseGame.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonNetworkStreamPhaseGame.cpp) içinde:
  - `TPacketGCDamageInfo` paketinde `bSelf == true` durumunda `OnTakeDamage()`, `bSelf == false` durumunda `OnDealDamage()` tetiklendi.
  - `RecvDeadPacket()` içinde ana karakter öldüğünde `OnMainCharacterDead()` tetiklendi.
- **Python Kancaları:** [PythonCharacterManagerModule.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonCharacterManagerModule.cpp) içine `chrmgr.GetDPSStats()`, `chrmgr.ResetDPSSession()`, `chrmgr.ToggleDPSSession(bool)`, `chrmgr.GetCombatSecondsSinceLastAction()`, `chrmgr.GetDeathRecap()` eklendi.

### 2. Canlı DPS Ölçer HUD Widget'ı (D3.2 — `uidpsmeter.py`)
- [uidpsmeter.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uidpsmeter.py) eklendi.
- **Canlı Metrikler:**
  - Anlık rolling DPS (son 2 saniyelik hareketli pencere).
  - Ortalama DPS (seans hasarı / toplam süre).
  - Zirve (Peak) DPS.
  - Toplam hasar, toplam isabetli vuruş.
  - Kritik vuruş yüzdesi (`%`) ve Delici vuruş yüzdesi (`%`).
  - Seans süresi kronometresi.
- **Kontroller:** Sıfırla (Reset) ve Duraklat/Devam Et (Pause/Resume) butonları.
- **Erişim:** `Shift + F12`, `/dps` sohbet komutu veya Sistem Hub.

### 3. Ölüm Analizi ve Darbe Zaman Çizelgesi (D3.3 — `uideathrecap.py`)
- [uideathrecap.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uideathrecap.py) eklendi.
- **Analiz Bileşenleri:**
  - Son ölümcül darbe kartı (öldüren canavar/oyuncu adı, ölümcül hasar miktarı, normal/kritik/delici bayrağı).
  - Son 5 saniyede alınan toplam kümülatif hasar göstergesi.
  - Son 8 hasar olayını içeren kronolojik zaman çizelgesi (vuran, hasar, bayrak, kaç ms önce gerçekleştiği).
- **Canlanma Ekranı Entegrasyonu:** [uirestart.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uirestart.py) içine kırmızı temalı "Ölüm Analizi" butonu eklendi; oyuncu öldüğünde canlanmadan önce veya sonra darbe analizini inceleyebilir.
- **Erişim:** Yeniden başlama diyaloğundaki buton, `/death` sohbet komutu veya Sistem Hub.

### 4. Build Profilleri ve 1-Tık Güvenli Değişim (D3.1 — `uibuildprofiles.py`)
- [uibuildprofiles.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uibuildprofiles.py) eklendi.
- **Özellikler:**
  - 3 bağımsız profil slotu (varsayılan: Farm, Boss, Zindan).
  - Profilleri özel olarak isimlendirme (Rename dialog).
  - Üzerindeki tüm kuşanılmış eşyaları profilde saklama ve görsel ikonlarla önizleme.
  - Tek tıkla güvenli envanter takası (`net.SendItemUsePacket`).
  - **Savaş Kilidi (Combat Lock):** Son hasar verme veya alma üzerinden 3.0 saniye geçmemişse (`chrmgr.GetCombatSecondsSinceLastAction() < 3.0f`) değişim engellenir, oyuncuya uyarı mesajı verilir.
  - Mühür Kasası (Seal Vault) yükleme profilleriyle tam senkronizasyon.
- **Erişim:** `B` kısayolu, `/build` sohbet komutu veya Sistem Hub.

### 5. Sistem & Arayüz Entegrasyonları
- [interfacemodule.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/interfacemodule.py): Pencereler kaydedildi, `ToggleDPSMeterWindow`, `OpenDeathRecapWindow`, `ToggleBuildProfilesWindow` ve `Close()` yıkım temizlikleri eklendi.
- [systemhubmodel.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/systemhubmodel.py): `buildstudio`, `dpsmeter`, `deathrecap` arama ve menü girdileri tanımlandı.
- [game.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/game.py): `DIK_B` ve `Shift + DIK_F12` kısayol eşlemeleri yapıldı.
- [uichat.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uichat.py): `/dps`, `/build`, `/death` komutları yerel arayüze bağlandı.

### Değişen / Eklenen Dosyalar
- `.gitignore`
- `docs/LOCAL_DEV_LOG.md`
- `m2dev-client-src/src/UserInterface/Locale_inc.h`
- `m2dev-client-src/src/UserInterface/PythonApplication.h`
- `m2dev-client-src/src/UserInterface/PythonCharacterManagerModule.cpp`
- `m2dev-client-src/src/UserInterface/PythonCombatTracker.cpp` *(Yeni)*
- `m2dev-client-src/src/UserInterface/PythonCombatTracker.h` *(Yeni)*
- `m2dev-client-src/src/UserInterface/PythonNetworkStreamPhaseGame.cpp`
- `m2dev-client/assets/root/game.py`
- `m2dev-client/assets/root/interfacemodule.py`
- `m2dev-client/assets/root/systemhubmodel.py`
- `m2dev-client/assets/root/uibuildprofiles.py` *(Yeni)*
- `m2dev-client/assets/root/uichat.py`
- `m2dev-client/assets/root/uideathrecap.py` *(Yeni)*
- `m2dev-client/assets/root/uidpsmeter.py` *(Yeni)*
- `m2dev-client/assets/root/uirestart.py`

---

## 📌 Kayıt 4: D4.2 & D4.3 — Yönlendirme: Canavar Bilgi Kartı (D4.2) ve "Ne Yapmalıyım?" İlerleme Rehberi Paneli (D4.3)

- **Tarih:** 18 Ekim 2026, 00:27
- **Yerel Dal (Branch):** `codex/mob-info-journey-guide`
- **Durum:** ✅ Yerel MSVC 2022 derlendi (0 hata), Metin2_Release.exe güncellendi ve dağıtıldı, Python syntax ve modern UI testleri geçti (0 hata). GitHub Actions kota kısıtlaması nedeniyle PR açılmadı, uzak depoya push edilmedi.

### 1. C++ İstemci Veri Kancaları (`PythonNonPlayerModule.cpp`)
- [PythonNonPlayerModule.cpp](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client-src/src/UserInterface/PythonNonPlayerModule.cpp) içine yeni API fonksiyonları eklendi:
  - `nonplayer.GetVnumByVID(vid)`: Hedeflenen varlığın mob vnum değerini C++ çekirdeğinden döndürür.
  - `nonplayer.GetMobTable(vnum)`: `mob_proto` içindeki seviye, derece (rank), HP, defans, exp, gold, 17 race/element bayrağı, 11 direnç ve 6 efsun değerini Python sözlüğü (dict) olarak döndürür.
  - 17 element ve ırk sabiti ihraç edildi (`RACE_FLAG_ATT_ELEC`, `RACE_FLAG_ATT_FIRE`, `RACE_FLAG_ATT_ICE`, `RACE_FLAG_ATT_WIND`, `RACE_FLAG_ATT_EARTH`, `RACE_FLAG_ATT_DARK`, `RACE_FLAG_ANIMAL`, `RACE_FLAG_UNDEAD`, `RACE_FLAG_DEVIL`, `RACE_FLAG_HUMAN`, `RACE_FLAG_ORC`, `RACE_FLAG_MILGYO` vb.).

### 2. Canavar ve Boss Bilgi Kartı (D4.2 — `uimobinfo.py`, `mobinfodata.py`)
- [mobinfodata.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/mobinfodata.py): Element ve zayıflık ayrıştırıcı, yaygın canavarlar, metin taşları ve patronlar için değerli ganimet eşleme tablosu.
- [uimobinfo.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uimobinfo.py): Glassmorphic canavar bilgi kartı:
  - Canavar adı, seviye ve patron/kral rozetleri.
  - Maksimum HP, defans, taban exp ve yang aralığı.
  - Element rozetleri (🔥 Ateş, ❄️ Buz, ⚡ Şimşek, 🌪️ Rüzgar, ⛰️ Toprak, 🌑 Karanlık).
  - Etkili efsunlar ve zayıflıklar (Örn: 😈 Şeytan, 💀 Ölümsüz, 🐾 Hayvan, 👹 Ork vb.).
  - Önemli ve değerli ganimetler listesi (nadirliğe göre renklendirilmiş).
  - Keşif Haritası bağlantı butonu (`[ Keşif Haritasında Bul (F5) ]`).
- **Hedef Tahtası Entegrasyonu:** [uitarget.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uitarget.py) içinde bir canavar veya boss hedeflendiğinde HP barının yanında `[ Bilgi ]` butonu görüntülenir; tıklandığında anında hedef canavarın detaylı kartı açılır.

### 3. "Ne Yapmalıyım?" İlerleme Rehberi Paneli (D4.3 — `uiwhattodo.py`)
- [uiwhattodo.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiwhattodo.py) eklendi.
- Karakterin anlık seviyesine göre dinamik olarak hesaplanan 4 akıllı tavsiye kartı:
  1. **🎯 En Verimli Kasılma Alanı (Optimal Leveling):** Seviye bandına en uygun harita, canavar grupları ve tek tıkla doğrudan ışınlanma sağlayan `[ Oraya Işınlan ]` butonu (`/discovery_warp`).
  2. **⚔️ Öncelikli Güçlenme & Farm Hedefi (Gear & Power):** Seviyeye uygun silah/zırh yükseltme, efsunlama ve biyolog teslimat hedefleri.
  3. **🏰 Önerilen Zindan & Boss Hedefi:** Seviyeye uygun zindanlar (Maymun Zindanı, Şeytan Kulesi, Barones, Katakomb, Kristal Oda vb.).
  4. **💡 Taktiksel Tavsiye & İpuçları:** İlerleme ipuçları ve araçlara hızlı erişim kısayolları (`Keşif Haritası F5`, `Build Profilleri B`, `DPS Ölçer Shift+F12`).

### 4. Sistem ve Kısayol Entegrasyonları
- [systemhubmodel.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/systemhubmodel.py): `journey` ("Yolculuk Rehberi") girdisi aktif hale getirilip `ToggleJourneyGuideWindow`'a bağlandı.
- [interfacemodule.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/interfacemodule.py): `OpenMobInfoWindow` ve `ToggleJourneyGuideWindow` metotları ile `Close()` bellek temizliği eklendi.
- [game.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/game.py): `self.targetBoard.BindInterface(self.interface)` bağlandı; `H` tuşu Yolculuk Rehberi penceresini açacak şekilde eşlendi (`app.DIK_H`).
- [uichat.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uichat.py): `/guide`, `/neyapmaliyim`, `/rota` sohbet komutları eklendi.

### Değişen / Eklenen Dosyalar
- `docs/LOCAL_DEV_LOG.md`
- `m2dev-client-src/src/UserInterface/PythonNonPlayerModule.cpp`
- `m2dev-client/assets/root/game.py`
- `m2dev-client/assets/root/interfacemodule.py`
- `m2dev-client/assets/root/mobinfodata.py` *(Yeni)*
- `m2dev-client/assets/root/systemhubmodel.py`
- `m2dev-client/assets/root/uichat.py`
- `m2dev-client/assets/root/uimobinfo.py` *(Yeni)*
- `m2dev-client/assets/root/uitarget.py`
- `m2dev-client/assets/root/uiwhattodo.py` *(Yeni)*

---

## 📌 Kayıt 5: D2 — Topluluk Araçları: Unvan & Rozet Sistemi (D2.1), Zindan Grup Bulucu LFG (D2.2) & Parti Ganimet Kuralları (D2.3)

- **Tarih:** 18 Ekim 2026, 00:35
- **Yerel Dal (Branch):** `codex/community-titles-lfg`
- **Durum:** ✅ Yerel Python syntax ve modern UI testleri geçti (0 hata). GitHub Actions kota kısıtlaması nedeniyle PR açılmadı, uzak depoya push edilmedi.

### 1. Unvan ve Rozet Sistemi (D2.1 — `uititlebadge.py`)
- [uititlebadge.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uititlebadge.py) eklendi.
- **14 Prestij Unvanı & Rozet Kataloğu:**
  - **PvE & Zindan:** *Ejderha Katili* (🐉), *Azrail'in Sonu* (💀), *Barones Avcısı* (🕷️), *Zindan Fatihi* (🏰).
  - **Keşif & Yolculuk:** *Kadim Kaşif* (🧭), *Sürgün Yolcusu* (⚡), *Büyük Usta* (🌟), *Yıldızların Efendisi* (✨).
  - **Zanaat & Gelişim:** *Usta Biyolog* (🌿), *Demirci Dostu* (🔨), *Efsun Mimarı* (🔮), *Kadim Simyager* (💎).
  - **Topluluk:** *Pazar Baronu* (💰), *Şanlı Lider* (👑).
- **Canlı İsim Önizleme Kartı:** Seçilen unvanın renkli rozetiyle karakter ismi üzerinde nasıl duracağı anlık olarak sergilenir (`[ 🐉 Ejderha Katili ] KarakterAdı`).
- **Kalıcı Yapılandırma:** Aktif unvan seçimi `config/title_data.json` içinde karakter adına özel saklanır (`SaveActiveTitle`, `GetActiveTitle`).
- **Erişim:** `/title`, `/unvan` sohbet komutları veya Sistem Hub.

### 2. Zindan Grup Bulucu ve LFG Lobisi (D2.2 — `uilfg.py`)
- [uilfg.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uilfg.py) eklendi.
- **İki Sekmeli Lobi Merkezi:**
  - **Açık Lobiler:** Tüm aktif zindan takımlarının listesi (Zindan Adı, Lider, Seviye Sınırı, Aranan Rol, Doluluk ve Açıklama). Tek tıkla `[ Katıl ]` (liderle fısıltı açar) ve `[ Yenile ]`.
  - **+ Yeni Lobi Kur:** Zindan seçimi (Kule, Barones, Katakomb, Kristal Oda, Nemere, Razadör, Kadim Zindanlar), aranan rol (🛡️ Tank, ⚔️ DPS, 💖 Şifacı/Destek, 🌐 Herhangi), minimum seviye sınırı ve özel açıklama girişi.
- **Erişim:** `L` kısayolu (`DIK_L`), `/lfg`, `/grup` sohbet komutları veya Sistem Hub.

### 3. Parti Ganimet Dağıtım Kuralları (D2.3 — `uiparty.py`)
- [uiparty.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiparty.py) içine parti ganimet paylaşım kontrolleri eklendi:
  - Parti menüsüne `Ganimet Kuralı` butonu entegre edildi.
  - Parti lideri tek tıkla 3 mod arasında geçiş yapabilir:
    - `Drop: Serbest` (Herkes kendi düşürdüğü ganimeti alır).
    - `Drop: Sırayla` (Ganimetler parti üyelerine sırayla paylaştırılır).
    - `Drop: Rastgele` (Ganimetler parti üyelerine şans zarıyla dağıtılır).
  - Kural değiştiğinde parti kanalında (`CHAT_TYPE_PARTY`) tüm üyelere otomatik bildirim metni gönderilir.

### 4. Sistem ve Kısayol Entegrasyonları
- [interfacemodule.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/interfacemodule.py): `ToggleTitleBadgeWindow` ve `ToggleLFGWindow` pencereleri kaydedildi, `Close()` bellek temizliği bağlandı.
- [systemhubmodel.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/systemhubmodel.py): `titles` ve `lfg` katalog girdileri eklendi.
- [game.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/game.py): `L` tuşu LFG penceresini açacak şekilde eşlendi (`app.DIK_L`).
- [uichat.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uichat.py): `/title`, `/unvan`, `/lfg`, `/grup`, `/parti_bul` komutları yerel arayüze bağlandı.

### Değişen / Eklenen Dosyalar
- `docs/LOCAL_DEV_LOG.md`
- `m2dev-client/assets/root/game.py`
- `m2dev-client/assets/root/interfacemodule.py`
- `m2dev-client/assets/root/systemhubmodel.py`
- `m2dev-client/assets/root/uichat.py`
- `m2dev-client/assets/root/uilfg.py` *(Yeni)*
- `m2dev-client/assets/root/uiparty.py`
- `m2dev-client/assets/root/uititlebadge.py` *(Yeni)*

---




## 📌 Kayıt 6: D5 — Kozmetik ve Uzun Vadeli Deneyim: Gardırop & Transmog Önizleme (D5.1), Sinematik Fotoğraf Modu (D5.2) & Ücretsiz Sezon Yolculuğu (D5.3)

- **Tarih:** 18 Ekim 2026, 00:45
- **Yerel Dal (Branch):** `codex/cosmetic-wardrobe-photo`
- **Durum:** ✅ Yerel Python syntax ve modern UI testleri geçti (0 hata). GitHub Actions kota kısıtlaması nedeniyle PR açılmadı, uzak depoya push edilmedi.

### 1. Gardırop ve Transmog Önizleme Sistemi (D5.1 — `uiwardrobe.py`, `wardrobedata.py`)
- [wardrobedata.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/wardrobedata.py): 30+ popüler ve ikonik transmog eşyasını (Kostümler, Saç Stilleri, Silah Görünümleri, Binekler, Auralar) 5 nadirlik seviyesinde (Sıradan, Nadir, Destansı, Efsanevi, Mitolojik) ve detaylı kazanım kaynaklarıyla tanımlayan veri kataloğu.
- [uiwardrobe.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiwardrobe.py): Modern glassmorphic koleksiyon paneli:
  - Kategori sekmeleri (`Tümü`, `Kostüm`, `Saç`, `Silah`, `Binek`, `Aura`).
  - Anlık arama kutusu ve koleksiyon ilerleme yüzdesi (`N / 30 (%XX) Açıldı`).
  - Sol taraf: Kaydırılabilir eşya listesi, nadirlik renkleri ve kilit durum etiketleri.
  - Sağ taraf: Seçili eşya detay kartı, hikaye metni, düşme/kazanım yolu.
  - **Canlı Manken Önizleme (`[ Önizle / Dene ]`):** Karakter üzerinde `chr.SetArmor`, `chr.SetWeapon`, `chr.ChangeHair` çağrılarıyla anında giydirip önizleme sağlar.
  - **Sıfırlama (`[ Görünümü Sıfırla ]`):** `chr.Refresh()` ile orijinal ekipmana anında geri dönüş.
  - **Kalıcı Transmog (`[ Transmog Olarak Uygula ]`):** Açılmış görünümleri `config/wardrobe_active.json` içinde saklar.
  - Kısayol: `K` tuşu (`DIK_K`), `/wardrobe`, `/gardırop`, `/transmog` sohbet komutları veya Sistem Hub.

### 2. Sinematik Fotoğraf Modu & Kamera Stüdyosu (D5.2 — `uiphotomode.py`)
- [uiphotomode.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiphotomode.py): Ekran görüntüsü ve video çekimleri için profesyonel fotoğraf stüdyosu modu:
  - Açıldığında oyun HUD'unu (TaskBar, MiniMap, Chat, Envanter vb.) tamamen gizler ve önceki kamera pozisyonunu hafızaya alır.
  - Ekranın alt kısmına şık, yarı saydam yüzen kontrol çubuğu yerleştirir:
    - **Kamera Kontrolleri:** Zoom (-/+), Düşey Açı (Pitch ^/v), Yatay Döndürme (Yaw </>) ve Kamera Yüksekliği (Boy ^/v).
    - **Görsel Filtre Döngüsü:** Doğal, Canlı Renkler, Sinematik ACES, Siyah-Beyaz (Noir), Sıcak Günbatımı, Soğuk Gece Ayazı.
    - **Filigran (Watermark):** Sağ alt köşede Rokin2/M2DEV logosunu açıp kapatabilme.
    - **Temiz Görünüm (`H`):** Kontrol çubuğunu da gizleyerek ekranda hiçbir arayüz bırakmadan saf manzara görünümü.
    - **Deklanşör (`[ FOTO ÇEK ]` veya `Space`):** Ekran flaşı animasyonu, deklanşör sesi ve `grp.SaveScreenShotToPath` ile yüksek çözünürlüklü ekran görüntüsü kaydı (`screenshot/` klasörüne).
  - `ESC` ile çıkıldığında tüm HUD arayüzünü ve orijinal kamera açısını eksiksiz geri yükler.
  - Kısayol: `Ctrl + F12` veya `/photo`, `/fotograf` sohbet komutları.

### 3. Ücretsiz Sezon Yolculuğu (D5.3 — `uiseasonpass.py`, `seasondata.py`)
- [seasondata.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/seasondata.py): Sezon 1: "Kadim Ejderhanın Uyanışı" 30 Seviyeli ücretsiz sezon bileti kataloğu.
  - 30 Seviye ödül yolu (Kozmetik unvanlar, transmog zırh/bandana parçaları, binek süresi, efsun ve yükseltme paketleri, çırak yolculuk sandıkları).
  - 6 Günlük Görev (Metin Avcısı, Boss İnfazcısı, Keşif Tutkusu, Zindan Akını, Doğal Zenginlik, Pazar Çarkı - 100-250 DP).
  - 4 Haftalık Görev (Büyük Metin Kıyımı, Zindan Maratonu, Usta Avcı, Zanaatın Ustası - 600-1000 DP).
- [uiseasonpass.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiseasonpass.py): Modern 2 sekmeli sezon arayüzü:
  - Kademe ilerleme çubuğu (`Seviye N / 30 - X / 1.000 DP (%YY)`).
  - Ödül Talep Butonu (`[ ÖDÜLÜ AL ]`): Açılan kademe ödüllerini teslim alır; kozmetik ödüller otomatik olarak Gardırop kütüphanesinde açılır.
  - Görev sekmesi: Günlük ve haftalık görevlerin hedefleri, mevcut ilerleme barları ve kazanılacak Sezon DP'leri.
  - Kalıcı durum: `config/season_progress.json`.
  - Kısayol: `J` tuşu (`DIK_J`), `/season`, `/sezon`, `/battlepass` sohbet komutları veya Sistem Hub.

### 4. Sistem ve Arayüz Entegrasyonları
- [interfacemodule.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/interfacemodule.py): `ToggleWardrobeWindow`, `TogglePhotoModeWindow`, `ToggleSeasonPassWindow` eklendi.
- [systemhubmodel.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/systemhubmodel.py): `styles`, `wardrobe`, `photo`, `season` katalog girdileri bağlandı.
- [game.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/game.py): `DIK_J` (Sezon), `DIK_K` (Gardırop) ve `Ctrl + DIK_F12` (Fotoğraf Modu) kısayolları eklendi.
- [uichat.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uichat.py): `/wardrobe`, `/gardırop`, `/photo`, `/fotograf`, `/season`, `/sezon` komutları bağlandı.
- [tools/ui/check_modern_ui.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/tools/ui/check_modern_ui.py): Buton assertion'ı pazar geçmişi genişletmesine uyumlu hale getirildi.

### Değişen / Eklenen Dosyalar
- `docs/LOCAL_DEV_LOG.md`
- `m2dev-client/assets/root/game.py`
- `m2dev-client/assets/root/interfacemodule.py`
- `m2dev-client/assets/root/seasondata.py` *(Yeni)*
- `m2dev-client/assets/root/systemhubmodel.py`
- `m2dev-client/assets/root/uichat.py`
- `m2dev-client/assets/root/uiphotomode.py` *(Yeni)*
- `m2dev-client/assets/root/uiseasonpass.py` *(Yeni)*
- `m2dev-client/assets/root/uiwardrobe.py` *(Yeni)*
- `m2dev-client/assets/root/wardrobedata.py` *(Yeni)*
- `tools/ui/check_modern_ui.py`

---



## 📌 Kayıt 7: C4 — İçerik: Haftalık Etkinlik Takvimi (C4.1), OX Bilgi Yarışması (C4.2) & Yan Meslek Ritim Mini-Oyunu (C4.3)

- **Tarih:** 18 Ekim 2026, 00:55
- **Yerel Dal (Branch):** `codex/content-wiki-events`
- **Durum:** ✅ Yerel Python syntax ve modern UI testleri geçti (0 hata). GitHub Actions kota kısıtlaması nedeniyle PR açılmadı, uzak depoya push edilmedi.

### 1. Haftalık Etkinlik Takvimi & Programı (C4.1 — `uieventcalendar.py`, `eventcalendardata.py`)
- [eventcalendardata.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/eventcalendardata.py): 7 Günlük haftalık döngüde planlanan sunucu etkinlikleri (Ayışığı Define Sandığı, Altıgen Hediye Paketi, Çift Boss Sandığı Drobu, %50 EXP/Yang Festivali, Zindan LFG Bonusu, Büyük OX Yarışması, Dünya Bossu İstilası).
  - Canlı saat/dakika takibi (`GetActiveAndNextEvent`): Aktif etkinlik ve bir sonraki etkinliğe kalan süreyi otomatik hesaplar.
- [uieventcalendar.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uieventcalendar.py): Modern glassmorphic takvim arayüzü:
  - En üstte anlık canlı durum bildirim barı (`🟢 ŞU AN AKTİF: ...` veya `⏳ YAKLAŞAN: ...`).
  - 7 Günlük hızlı seçim sekmeleri (Mevcut gün `(Bugün)` etiketiyle otomatik vurgulanır).
  - Etkinlik kartları listesi ve sağ panelde detaylı etkinlik açıklaması, ganimet/bonus bilgileri.
  - Kısayol: `F10` tuşu (`DIK_F10`), `/event`, `/etkinlik`, `/takvim` sohbet komutları veya Sistem Hub.

### 2. Metin2 Wiki ve Genel Kültür Bilgi Yarışması (C4.2 — `uiquizox.py`, `quizdata.py`)
- [quizdata.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/quizdata.py): Metin2 zindanları, silahları, biyolog görevleri, efsunları ve oyun mekanikleri hakkında 20+ doğrulanmış soru havuzu.
- [uiquizox.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiquizox.py): İnteraktif OX yarışması penceresi:
  - 15 saniyelik pürüzsüz geri sayım zamanlayıcı çubuğu.
  - Soru ve kategori kartı.
  - Büyük `[ O — DOĞRU ]` ve `[ X — YANLIŞ ]` seçim butonları.
  - Cevap sonrası açıklayıcı bilgi kutusu, doğru cevap serisi (`Streak`) sayacı ve toplam skor puanı.
  - Kısayol: `O` tuşu (`DIK_O`), `/ox`, `/quiz`, `/bilgi` sohbet komutları veya Sistem Hub.

### 3. Balıkçılık & Madencilik Yan Meslek Ritim Mini-Oyunu (C4.3 — `uiminigamegathering.py`)
- [uiminigamegathering.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiminigamegathering.py): Pasif bekleme yerine aktif beceri odaklı zamanlama mini-oyunu:
  - Salınan dinamik ibre (oscillating pointer needle).
  - Yeşil Başarı Alanı (%35 - %65) ve Altın Kusursuz Alanı (%46 - %54).
  - `SPACE` veya `[ YAKALA / VUR ]` ile anlık zamanlama vuruşu:
    - **Kusursuz (Perfect):** Altın Sudak, Nadir Beyaz İnci, Saf Kristal Cevher + x2 Ustalık Deneyimi (+50 DP).
    - **Başarılı (Good):** Standart balık/cevher avı (+20 DP).
    - **Iska (Miss):** Misina koptu / taş kırıldı (+5 DP).
  - 10 Seviyeli Yan Meslek Ustalık İlerlemesi (`config/gathering_mastery.json`).
  - Sohbet komutları: `/fish`, `/balik`, `/mine`, `/maden` veya Sistem Hub.

### 4. Sistem ve Kısayol Entegrasyonları
- [interfacemodule.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/interfacemodule.py): `ToggleEventCalendarWindow`, `ToggleQuizOxWindow`, `ToggleGatheringMinigame` metotları tanımlandı.
- [systemhubmodel.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/systemhubmodel.py): `calendar`, `quiz`, `gathering` menü girdileri bağlandı.
- [game.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/game.py): `F10` takvime, `O` OX yarışmasına bağlandı.
- [uichat.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uichat.py): `/event`, `/etkinlik`, `/ox`, `/quiz`, `/fish`, `/mine` komutları bağlandı.

### Değişen / Eklenen Dosyalar
- `docs/LOCAL_DEV_LOG.md`
- `m2dev-client/assets/root/eventcalendardata.py` *(Yeni)*
- `m2dev-client/assets/root/game.py`
- `m2dev-client/assets/root/interfacemodule.py`
- `m2dev-client/assets/root/quizdata.py` *(Yeni)*
- `m2dev-client/assets/root/systemhubmodel.py`
- `m2dev-client/assets/root/uichat.py`
- `m2dev-client/assets/root/uieventcalendar.py` *(Yeni)*
- `m2dev-client/assets/root/uiminigamegathering.py` *(Yeni)*
- `m2dev-client/assets/root/uiquizox.py` *(Yeni)*

---


## 📌 Kayıt 8: C2 & C3 — İçerik: Kadim Geçitler Atlas Ağı (C2) & Kristal Savunma Dalgası (C3)

- **Tarih:** 18 Ekim 2026, 01:05
- **Yerel Dal (Branch):** `codex/content-portals-wave-defense`
- **Durum:** ✅ Yerel Python syntax ve modern UI testleri geçti (0 hata). GitHub Actions kota kısıtlaması nedeniyle PR açılmadı, uzak depoya push edilmedi.

### 1. Kadim Geçitler Atlas Ağı & Zorluk Kademeleri (C2 — `uiancientportals.py`, `ancientportalsdata.py`)
- [ancientportalsdata.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/ancientportalsdata.py): 6 Kadim Geçit Bölgesi kataloğu (Alevli Yarık, Donmuş Uçurum, Yıldırım Vadisi, Zehirli Bataklık, Karanlık Mahzen, Kadim Taş Zirvesi).
  - 10 Zorluk Kademesi (Kademe 1..10): Canavar HP/ATK çarpanları (x1.0..x7.5), artan ganimet ve tecrübe çarpanları (+%20..+%350).
  - Rastgele Zorluk Mutatörleri: Zehirli Zemin (%4 max HP/5s), Berserk Öfkesi (+%30 hız), Dikenli Zırh (%15 yansıtma), Büyü Bariyeri (%25 büyü direnci), Karanlık İnfilak (ölünce patlama).
  - İnfüzyon Rünleri: Bereket Rünü (+%50 drop), Bilgelik Rünü (+%50 EXP), Çift Sandık Rünü (2x garanti boss sandığı), Zaman Sınavı Rünü (8 dk sınır, x1.5 ödül).
- [uiancientportals.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiancientportals.py): Modern glassmorphic Atlas seçim paneli:
  - Sol taraf: 6 Kadim Geçit bölgesi kartı, element rozetleri ve seviye gereksinimleri.
  - Sağ taraf: Seçilen bölge ve boss detayları, kademe seçici (`<` / `>`), kademeye göre aktif mutatörler listesi ve seçilebilir infüzyon rünleri.
  - Seviye doğrulama kontrolü ve giriş akışı (`[ KADİM GEÇİDE GİRİŞ YAP ]`).
  - Kalıcı durum: `config/ancient_portals.json`.
  - Kısayol: `F10` tuşu (`DIK_F10`), `/portal`, `/gecit`, `/kadim` sohbet komutları veya Sistem Hub.

### 2. Kristal Savunma Dalgası ve Grup Arenası (C3 — `uiwavedefense.py`)
- [uiwavedefense.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uiwavedefense.py): Kooperatif 20 dalgalık merkez kristal savunma HUD widget'ı:
  - Ekranın sağ üst köşesinde kompakt, taşınabilir HUD paneli.
  - Kutsal Kristal Dayanıklılık Çubuğu (Dinamik yeşil/turuncu/kırmızı renk geçişli %100..0 HP barı).
  - Dalga sayacı (`Dalga: 1 / 20`), kalan canavar takibi (`Canavarlar: 25 / 25`).
  - Her 5 dalgada bir mini-boss ve final dalgasında Kadim Ejderha İstilası duyuru şeridi.
  - Hızlı aksiyon butonları: `[ Erken Dalga (+EXP) ]` ve `[ Savunma Taktikleri ]`.
  - Sohbet komutları: `/defense`, `/savunma`, `/dalga`, `/arena` veya Sistem Hub.

### 3. Sistem ve Kısayol Entegrasyonları
- [interfacemodule.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/interfacemodule.py): `ToggleAncientPortalsWindow` ve `ToggleWaveDefenseWidget` metotları tanımlandı.
- [systemhubmodel.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/systemhubmodel.py): `portals` ve `wavedefense` menü girdileri bağlandı.
- [game.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/game.py): `F10` tuşu Kadim Geçitler arayüzüne bağlandı.
- [uichat.py](file:///c:/Users/Ceyhun/Desktop/M2DEV/m2dev-client/assets/root/uichat.py): `/portal`, `/gecit`, `/defense`, `/dalga` komutları bağlandı.

### Değişen / Eklenen Dosyalar
- `docs/LOCAL_DEV_LOG.md`
- `m2dev-client/assets/root/ancientportalsdata.py` *(Yeni)*
- `m2dev-client/assets/root/game.py`
- `m2dev-client/assets/root/interfacemodule.py`
- `m2dev-client/assets/root/systemhubmodel.py`
- `m2dev-client/assets/root/uiancientportals.py` *(Yeni)*
- `m2dev-client/assets/root/uichat.py`
- `m2dev-client/assets/root/uiwavedefense.py` *(Yeni)*

---
