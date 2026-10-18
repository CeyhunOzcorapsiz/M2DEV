# Rakip analizi: Nihor2, Celestial World, Origins2 (Ekim 2026)

Amaç: üç sunucunun oyuncuya sunduğu sistemleri çıkarmak, bizde eksik olanları bulmak ve
**kendi tarzımızda, farklı** karşılıklarını planlamak. Kural değişmedi: isim, sayı ve mekanik
birebir alınmaz (bkz. `VISION.md`, issue #21). Bu belge fikir envanteridir, kopya listesi değildir.

## Yöntem ve sınırlar

- Yalnızca açık duran veriler incelendi; hiçbir koruma, şifre veya anti-cheat aşılmadı.
  - **Celestial:** daha önce çıkarılmış `Celestial_extracted` (291 Python modülü, 80 arayüz modülü, İngilizce/Almanca locale).
  - **Nihor2:** paketler (`*.jinteia`) şifreli, açılmadı. Exe'nin içinde düz metin olarak duran **derlenmiş modül adları** (~200 `ui*.cpp`), ağ fonksiyon adları ve `metin2.toml` ayar dosyası okundu.
  - **Origins2:** exe'deki düz metin ağ fonksiyon adları (~330 `Send*`/`Recv*`) ve dosya düzeni okundu. `ninjeye.dll` (anti-cheat) incelenmedi.
- Kullanılan araçlar:
  - REA + Ghidra: kurulumun doğrulanması ve kendi PackMaker'ımızla test.
  - PE bölüm entropisi: üç exe de paketlenmemiş.
  - Salt okunur string taraması.
- Ghidra ile tam decompile **yapılmadı**: exe'ler 95 MB, disk 4 GB boş. Ayrıca derin analiz sistemlerin listesine bir şey katmıyor; mekanikler sunucu tarafında.
- **Gizlilik:** Origins klasöründeki `settings.db`, kayıtlı hesap/şifre (şifreli) ve başka oyuncuların karakter adlarını içeriyor. Yalnızca tablo yapısı not edildi; kopya silindi, içerik kullanılmadı. **Bu klasör paylaşılmamalı.**

## 1. Üç sunucunun ortak sistemleri ve bizdeki karşılığı

Durum sütunu: ✅ var · 🟡 kısmi/kusurlu · ❌ yok · ⛔ bilinçli olarak yapmayacağız

| Alan | Nihor2 | Celestial | Origins2 | Bizde | Durum |
|---|---|---|---|---|---|
| Pazar arama + ışınlanma + çoklu alım | PrivateShopSearch, OfflineShopWarp | Auktionshaus | SearchShop (warp, multi-buy) | offline_shop, market_history | 🟡 arama var, ışınlan/çoklu alım yok |
| Satış geçmişi / fiyat hafızası | SalesHistory, AuctionWallet | AH istatistik | SellHistory, istemcide fiyat hafızası | char_market_history | 🟡 |
| Binek sistemi (koleksiyon, isim, stat, skin) | Mount* (alloc/rename/reset), MountCompanionHUD | mountsystem (skin, favori, stat) | npc_mount | sadece at | ❌ |
| Pet v2 (sefer, ustalık, ekipman, loot filtresi) | PetExpedition, PetMastery, PetEquipment, PetLootFilter | petsystem stat | GrowthPet (yumurta, evrim, beceri) | PetSystem (eski) | ❌ |
| Av görevleri (seç/yeniden at/zorluk) | BountySystem (lucky roll, reroll, slot) | bounty hunt (9 tip, zorluk, reroll) | Champion/Elemental/Glove/Delivery, MissionBook | contract, biologist | 🟡 |
| Günlük görev panosu + itibar mağazası | DailyQuest (reroll), ReputationShop | – | GlobalMissions | sezon görevleri | ❌ |
| Zindan paneli (bekleme, sıralama, ışınlan, haftalık limit) | DungeonInfo/Cooltime/Ranking/Warp | dungeontask | DungeonLimits/WeeklyStock/Skip/Ranking | dungeoninfo, dungeonhud | 🟡 sıralama/limit yok |
| Sıralama + istatistik | highscore, dragonlairranking | highscore + 30 istatistik | rankings_system, GameStatistics | achievement | ❌ |
| Oyun içi wiki / mob ve drop bilgisi | inGameWiki (+karşılaştırma) | mobinfo (/find, önizleme) | WikiRequestInfo, Monster/ChestDropInfo | mobinfo, explorationmap | 🟡 |
| Switchbot (sunucu tarafı) | Switchbot* | cw_switchbot (istemci) | SwitchbotAction | switchbot | ✅ |
| Loot filtresi / drop engelleme | PetLootFilter | lootfilter, blockdrop | PickUpAround | lootfilter | ✅ |
| DPS ölçer / ölüm analizi / loot takibi | DamageMeter, DeathRecap, LootTracker | deathcause | farming_tracker, FarmingSession | dpsmeter, deathrecap, LiveLoot | 🟡 LiveLoot çalışmıyor |
| Depo sekmeleri (isim, yükseltme, sıralama) | SafeboxTabRename/Upgrade/Sort/Affinity | – | – | account/material storage | 🟡 |
| Envanter: kategori, böl, çoklu kullan, toplu yok et | CategoryInventory, ItemSplit, DestroyMulti | inventorysearch | MultipleUse, InventoryUnlock | sort | 🟡 |
| Ekipman sayfaları / hızlı değişim | EmblemQuickSwap | fastequip | EquipmentChanger (sayfa, DS destesi) | buildprofiles | ✅ |
| Zanaat / dövme / birleştirme / parçalama | CraftingBench, ItemForge, ItemCombination, Salvage | amulet craft/fusion, powerstone | ItemCombination, AuraRefine | cube, attr_refine | 🟡 |
| Unvan | SetTitle | titles (istatistik) | – | char_title | ✅ |
| Görünüm: kostüm kitabı, beceri/aura rengi | SkillCostumeBook, ChangeLook, SkillColor | – | SaveSkillColor/AuraColor, CostumeBind | wardrobe | 🟡 renk yok |
| Mini oyunlar + giriş ödülü | Attendance, Roulette, Rumi, Yutnori, FishEvent | – | Rumi, Fish, WheelOfDestiny, WorldCup | gathering, quiz | 🟡 giriş takvimi yok |
| Dünya boss'u / dünya olayı | WorldBossInfo, WorldEvent | – | WORLD_BOSS paneli | event_calendar, wave_defense | 🟡 boss takibi yok |
| Grup bulucu | – | – | PartyFinder (+arkadaş daveti) | lfg | ✅ |
| Kalıcı sohbet grupları, okundu bilgisi, tepki | ChatMessengerToast | – | Group*, WhisperRead/Reaction/Edit | messenger | ❌ |
| Bot önleme (captcha/quiz/PIN) | HGuard, Pin | autoban quiz | CaptchaResponse | – | ❌ **canlı için kritik** |
| GM paneli (adli inceleme, etkinlik, grafik) | GmDashboard/Forensics/Events/Charts | – | – | cmd_gm | ❌ |
| Çökme raporlayıcı + patcher | – | – | BugSplat, CrashRpt, Patcher | – | ❌ |
| Discord durumu | discord-rpc | – | discord_game_sdk | – | ❌ (küçük iş) |
| Davet/referans | – | – | ReferralCode | – | ❌ |
| Gösterim ayarları (mob yoğunluğu, metin/boss boyu, diğer oyuncu efektleri, gamepad) | metin2.toml, gamepadconfig | visualeffects | KingdomBalance (PvP) | modernsettings, crowd | 🟡 |
| PvP turnuvası, takım ölüm maçı, krallık dengesi | – | – | var | – | ⛔ PvE |
| Otomatik bağırma (auto chat) | – | – | var (RMT ilanı için kullanılıyor) | – | ⛔ spam üretir |
| Çoklu hesap çiftçiliği (multi-farm) | – | – | MultiFarmSwitchState | – | ⛔ |

## 2. Rakiplerin zayıf noktaları (bizim fırsatımız)

1. **Celestial her şeyi sohbet komutuyla yapıyor** (`/roll_bounty_hunt`, `/craft_amulet`...).
   - Doğrulaması zayıf, hata ayıklaması zor.
   - Bizde her sistemin tipli bir paketi var ve sunucu doğruluyor; bunu sürdürelim.
2. **Celestial kalıntıları:** Almanca metinler ve hazır switchbot ("Switchbot V2.2 by Mijago"), cleverbot sohbet botu, Almanca pencereler. Bakım yükü yüksek, Türkçe deneyim yok.
3. **Origins çoklu hesabı ve RMT reklamını araçla destekliyor:** auto chat, multi-farm, "BUY DC/DR VOUCHER" ilanları. Ekonomi ve sohbet kirleniyor. Bizim cevabımız:
   - pazar sekmesi;
   - sunucu tarafı flood sınırı;
   - tek karakterle verimli PvE.
4. **Nihor çok büyük ve tek parça:** 95 MB exe, 7 GB şifreli paket. İçerik güncellemek ağır. Bizde veri dosyaları (`share/conf/*.txt`) ve flag'lerle hafif güncelleme.
5. **Üçünde de sistem sayısı fazla, yönlendirme zayıf.** Oyuncu "ne yapmalıyım" sorusunun cevabını bulamıyor. Bizim farkımız Sistem Merkezi + "Ne yapmalıyım" + hedef ağı; bunlar gerçekten çalışır hale getirilmeli.

## 3. Bizim tarafta zaten bilinen açıklar (18 Ekim yerel testinden)

- Giriş, seçme ve yükleme arka planları Gameforge'un resmi çizimleri ("Metin2", "By TMP4", "Episode" yazılı). **Yeni görsel şart.**
- Canlı Loot penceresi çalışmıyor ve Path of Exile para birimi adlarını gösteriyor.
- Görev adları Türkçe istemcide İngilizce.
- Kadim Geçitler bölge haritası (64) istemci atlasında `map_a2` olarak yükleniyor.
- Kadim Geçitler fikir olarak Celestial'ın "Celestial Portal / Rift Stone" sistemine (seviye, mod, bonus drop/EXP) yakın.
  - İsim, sayı ve mutatör listesi farklı; kopya değil.
  - Yine de farkı büyütmek için iki ek öneriyorum:
    - bölgeye özel hikâye hedefi;
    - parti rol hedefleri.

## 4. Plan (öncelik sırasıyla)

Her madde: Codex geliştirir, [K] olanlar Claude review'dan geçer. Her madde için önce nihor2.com veritabanında isim/etki/aralık araması yapılır.

### P0: Canlıya çıkmadan önce şart
| # | İş | Bizim farkımız |
|---|---|---|
| P0-1 | **Bot önleme** [K] | Rastgele aralıklı, oyun içi görsel soru (canavar/eşya tanıma). Yanlışta uyarı, tekrarda geçici kilit. Sunucu tarafı; istemciye cevap gönderilmez. |
| P0-2 | **Çökme raporu + güncelleyici** | Ücretsiz/açık kaynak çözüm (ör. Crashpad minidump'ları kendi sunucumuza). Sürüm kontrolü `_oyna`/patcher ile. |
| P0-3 | **GM paneli** [K] | Oyuncu işlem geçmişi (log tablosu), item izi, toplu duyuru, etkinlik başlat/durdur. Sadece GM yetkisiyle. |
| P0-4 | **Kendi görsellerimiz** | Giriş arkasında canlı harita sahnesi, seçme ve yükleme için kendi çizimlerimiz. Gameforge görselleri kaldırılır. |
| P0-5 | **Seans özeti** (LiveLoot yeniden) | Sunucudan gelen gerçek drop/yang olayları. Saatlik oran, kaynak bazlı döküm. Kendi eşya adlarımız. |

### P1: Oyuncuyu tutan çekirdek döngüler
| # | İş | Bizim farkımız |
|---|---|---|
| P1-1 | **Günlük pano + itibar** [K] | Rota Sözleşmeleri ile birleşir. Günde 3 seçilebilir hedef, haftalık telafi; itibar puanı kozmetik ve kolaylık mağazasında harcanır. Kumar/şans çarkı yok. |
| P1-2 | **Binek koleksiyonu** [K] | Binek = Yoldaş Merkezi'nin parçası. Koleksiyon hesap geneline açılır. Statlar savaşta güç değil; gezinti, toplama ve keşif bonusu (plan §2). |
| P1-3 | **Yoldaş v2** (pet sefer + ustalık) [K] | Seferler toplama mesleklerine malzeme getirir (ekonomiye bağlı). Ustalık rol yolları: Toplayıcı/Kâşif/Muhafız/Avcı. |
| P1-4 | **Zindan paneli tamamla** | Haftalık limit, kişisel en iyi süre, zorluk kademesi (Normal/Usta/Efsane), kendi dakika tabanımız. |
| P1-5 | **PvE sıralamaları** [K] | Sınıf ve parti ligleri; zindan süresi, geçit kademesi, sezon puanı. Haftalık sıfırlama, kozmetik ödül. |
| P1-6 | **Pazar: ışınlan + çoklu alım + fiyat grafiği** [K] | Satıcıya ışınlanma yerine **uzaktan satın alma** (posta kutusuna teslim): daha az dolaşma, dupe riski transaction'la kapalı. |

### P2: Kalite ve sosyal
| # | İş | Bizim farkımız |
|---|---|---|
| P2-1 | **Oyun içi ansiklopedi** | Mob, drop, zindan, sistem sayfaları; mevcut mobinfo + keşif haritası + "ne yapmalıyım" bağlantılı. Karşılaştırma görünümü. |
| P2-2 | **Depo sekmeleri** | İsim, renk, otomatik sıralama kuralı (malzeme→depo). |
| P2-3 | **Envanter kategorileri + toplu işlemler** | Böl, çoklu kullan, toplu sat/parçala onay ekranıyla. |
| P2-4 | **Giriş takvimi** | 28 günlük döngü, kaçırılan gün telafisi, kozmetik ağırlıklı. |
| P2-5 | **Sohbet grupları + okundu bilgisi** | Kalıcı küçük gruplar (statik parti, lonca alt grupları). Tepki ve düzenleme opsiyonel. |
| P2-6 | **Dünya boss takipçisi** | Takvim + canlı durum + kooperatif ödül paylaşımı (plan DÜNYA-02). |
| P2-7 | **Beceri/aura rengi** (kozmetik) | Gardırop altında, hesap geneli. |
| P2-8 | **Discord durumu + davet sistemi** | Davet edilen ve eden için kozmetik ödül; kötüye kullanım için seviye şartı. |
| P2-9 | **Gösterim ayarları** | Mob yoğunluğu, metin/boss boyutu, diğer oyuncu efektleri, gamepad. Mevcut ayar menüsüne eklenir. |

### Yapılmayacaklar
- PvP turnuvası, takım ölüm maçı, krallık dengesi (PvE only).
- Otomatik bağırma, çoklu hesap çiftçiliği desteği.
- Şans çarkı, rulet ve benzeri kumar mekanikleri (VISION).
- Rakip istemcilerin şifrelerini veya korumalarını çözmek.

## 5. Sonraki adım önerisi
P0-1 (bot önleme) ve P0-5 (seans özeti) ile başlamak: ikisi de küçük, canlı için gerekli ve
şu anki açıkları kapatıyor. P0-4 görsel kararı kullanıcıya ait (kaynak/lisans).
