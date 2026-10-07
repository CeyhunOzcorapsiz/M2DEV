# M2DEV — kaynak birleşimi ve global PvE teslimi

7 Ekim 2026. Kullanıcı hedefi: Nihor + Celestial + Origins'in güçlü yanlarını
birleştiren, özgün mekanikler ve modern UI ile daha iyi bir Metin2 özel sunucusu.
Oyuncular arası savaş yoktur; PvP, arena ve turnuva kapsam dışıdır. Yetkili sistem
tasarımı MASTER_PLAN.md; faz görevleri docs/tasks/; yerel teslim LIVE_IMPLEMENTATION_PLAN.md.

## Gerçek klasör envanteri

`C:\Users\Ceyhun\Desktop\M2DEV` altındaki bütün üst düzey klasörler dolaşıldı.
Dosya sayıları içerik envanteridir; her dosyanın satır satır incelendiği anlamına
gelmez. Git, CMakeFiles ve önbellek klasörleri atlandı. Server channel junction'ları
aynı share verisini tekrar gösterebilir; sayılar benzersiz asset toplamı değildir.

| Klasör | Dosya | Gerçek rol / gözlenen durum |
|---|---:|---|
| Nihor2 - Chronicles of Jinteia | 261 | Paketlenmiş istemci; 50 .jinteia arşivi. Sunucu kaynak kodu olarak birleştirilemez. Mekanik referansları docs/reference'de. |
| Celestial | 773 | Orijinal istemci, 129 .eix + 129 .epk. |
| Celestial_extracted | 21.799 | Çıkarılmış içerik; 2.913 GR2, 5.028 DDS, 2.671 TGA; map/model/efekt/UI/proto referansları. |
| Origins_extracted | 4 | Yalnız item_proto, mob_proto, İngilizce/Türkçe item isimleri; 7.020.103 byte. Tam Origins UI veya sunucu sistemi yok. |
| m2dev-client | 56.583 | Çalıştırılacak istemci, assets ve pack. Asset varlığı mekanik entegrasyon kanıtı değildir. |
| m2dev-client-src | 5.069 | İstemci kaynak + mevcut build çıktıları. |
| m2dev-server | 136.475 | Runtime, shared locale/map/quest ve channel kopya/junction'ları. |
| m2dev-server-src | 2.227 | Sunucu kaynak + mevcut build çıktıları. |
| metin2-eternexus | 87 | Paket araçları kaynakları. |
| tools | 28 | Yerel hedefteki önceki çıkarma/yardımcı araçlar; geliştirme worktree'sinde daha yeni test araçları ayrıca var. |
| docs | 7 | Yerel main'deki eski plan/referans seti; yeni planlar geliştirme branch'lerinde. |
| sql | 5 | Yerel main migration seti; geliştirme branch'indeki 006 hedefe uygulanmamış. |
| .subrepos_git_backup | 381 | Tarihsel Git yedekleri; aktif kaynak/asset sayılmaz. |

## Somut entegrasyon bulguları

- Celestial map index 360 `metin2_map_zombietower`, 361 `hightlevel_farm_map` ve
  istemci atlas kayıtları mevcut. 51081 sandığı ve 85119 materyali server drop,
  special item group ve client item list'te bulunuyor. Spawn/giriş/clear/tek ödül
  ve görsel sonuç canlı oyunda ayrıca test edilecek.
- Nihor amblem/rün/pet/portal referansları mevcut master planda kullanılıyor.
  Arşiv veya rehberin varlığı, M2DEV'de çalışan item/combat/DB sistemi değildir.
- Origins çıkarıcısının mevcut çıktısı dört tablodur. QoL mekanikleri M2DEV
  kaynaklarında tipli paketler ve sunucu doğrulamasıyla uygulanmalı; Origins
  istemci dosyalarını topluca kopyalamak bir entegrasyon yöntemi değildir.
- `cw_player.py`: Paragon cache'i yerel sabit değerler, `GetRune` sıfır tuple,
  `LootFilterPacket` boş. `uiparagon.py` eski chat komutları gönderiyor.
- `uiEmblem.py` slotları sabit dolu gösteriyor ve GM test komutları içeriyor.
  `ENABLE_EMBLEM_SYSTEM` mevcut baseline'da tanımlı olsa da bu ekran tam sistem
  sayılmaz. Genel oyuncu tesliminden önce prototip girişleri kapatılacak veya
  gerçek equip/persistence/protokolle değiştirilecek (FAZ 3/5/6).
- Modern UI PR #3–#9 kaynak çalışması; mevcut Desktop kurulumuna entegre edildiği
  ve oyun ekranlarında çalıştığı henüz doğrulanmadı. FAZ 1 teslimi bunları kapsamaz.
- Baseline `CPVPManager::CanAttack` FREE/GUILD/REVENGE oyuncu saldırı yollarını
  içeriyor. Yeni PvP geliştirmemek bu yolları otomatik kapatmaz: oyuncu→oyuncu hasar,
  düello ve lonca savaşı sunucuda kapatılmalı; PvE/parti yardım becerileri korunarak
  test edilmeli. Henüz oyunda savaşın engellendiği kanıtlanmış değildir.

## Yerel runtime — gerçek kontrol

MariaDB kurulu sürüm 13.0.2; başlangıçta daemon/core çalışmıyordu. Mevcut datadir
ve config ile daemon başlatıldı, port 3306 hazır ve mevcut uygulama kimliğiyle
salt okunur SQL bağlantısı başarılı. Player tablosu Aria; item/offline_shop/
offline_shop_item InnoDB. Player level SMALLINT UNSIGNED; mevcut mastery alanı var.
Bu gözlem yeni 006'nın uygulandığı veya tam ekonomi güvenliğinin sağlandığı anlamına
gelmez. Credentials ve oyuncu kimlikleri bu belgeye konulmadı.

### İlk gerçek teslim

47 dosya yedeklenip SHA256 ile doğrulanarak hedefe dağıtıldı: game/db ve channel
kopyaları, istemci, start.py, iki root dosyası, 16 dilin mob/item protosu ve iki
pack. 16 üretilen mob proto yeni DumpProto ile doğrulandı; BR eski uyumlu proto
korundu. MSVC istemci/DumpProto/PackMaker tekrar derlendi. Transaction flag kapalı,
session guard açık; SQL migration uygulanmadı; UI PR #3–#9 bu teslimde yoktur.

403 dosya / 195.208.960 byte durmuş MariaDB fiziksel yedeği hash ile doğrulandı.
Yedek sonrası bozuk `log.bootlog` ve `log.log` REPAIR/CHECK OK oldu; dört schema'nın
kilitli SQL dump'ı ve bütün eski runtime dosyaları korundu. Restore tatbikatı henüz
yapılmadı. Veritabanı/yedek içerikleri ve credentials Git'e eklenmedi.

DB/auth/CH1/CH99 süreçleri çalışıyor; 3306/9000/11000/11011/11991 TCP bağlantısı
başarılı. Kullanıcı **giriş ekranının açıldığını** doğruladı. Karakter login,
harita/farm, relog/kanal geçişi ve restart testi henüz yapılmadı.

Canlı kontrolde eksikler: CH1 MAP_ALLOW'da 360/361 yok; iki core syserr'de ilk
32–34 saniye ardından 39 saniyelik lag kayıtları var. Auth syserr boş; DB'de
TABLE_POSTFIX varsayılan uyarısı var. Lag yalnız ilk yükleme sayılmaz; sonraki
yerel oyun turunda zamanlama/host yükü ve ana thread işi ölçülerek çözülmeli.
MariaDB bütün interface'lerde dinliyor, yerel root bağlantısı parola doğrulaması
istemiyor; bu geliştirme config'i global yayın kapısını geçmez. Henüz ağ yayını
yapılmadı veya güvenli production config'i kurulmadı.

Dosya hash/flag/test kaydı: [yerel manifest](deployments/2026-10-07-phase-1-local.json).
Özel backup ve staging `m2dev-server-src/build/local-delivery-20261007/` altındadır.

## Ürün birleşimi

| Kaynak | Alınacak güçlü taraf | M2DEV'de geliştirme |
|---|---|---|
| Nihor | Beceri dönüştüren build, portal, pet ve anlamlı içerik kapıları | Kadim Mühür, Göksel Yazıt, ekol rezonansı, sınırlı Paragon ve sunucuda gerçek combat davranışı |
| Celestial | Gear/model/efekt, yüksek seviye farm ve zindan atmosferi | Tutarlı art/UI, kontrollü güç tavanları, geçerli map/mob/drop/refine eşleştirmesi |
| Origins | Kullanım kolaylığı ve veri/denge referansı | Gerçek switchbot/loot/QoL akışları; erişilebilir ve hızlı, tutarlı modern UI |
| M2DEV | Özgün birleşim | Aynı ekonomiye bağlı progression; kalıcı ve güvenli işlemler; açıklanabilir build/ödül ve kontrollü denge |

## Global oyuncu hedefi için kabul kapıları

1. **Şimdi yerel çalışan teslim:** eşleşen server/client/root/proto, SHA manifest,
   yedek ve geri dönüş; gerçek açılış/port/syserr, ardından login/harita/relog.
   FAZ 1'in hepsi bitene kadar ilk runtime teslimi ertelenmez. Eksik sistemler açıkça
   etiketlenir; PR merge ve main'e push yapılmaz.
2. **Dikey oyun dilimi:** 1–300 rota → Paragon/Yıldız → gerçek mühür build'i → ilk
   portal/zindan → tek ödül → pazar. Sonra pet/rün ve içerik merdiveni mevcut faz
   bağımlılık sırasıyla genişler. UI sonucu gerçek server olayına bağlıdır.
3. **İçerik ve ekonomi:** item/mob/map/quest/drop/refine ID eşleştirme manifest'i;
   dupe, kayıp teslim, relog/restart ve iki kanal yarış testleri; kontrollü sink/drop
   dengesi. Model, ikon, tooltip, locale ve paket aynı teslimde izlenir.
4. **Dil ve kullanıcı deneyimi:** EN/TR ilk tam dil turu, eksik çeviri raporu;
   locale değişimi, metin genişliği, font/glif, çözünürlük/DPI, hotkey ve FPS turu.
   Depoda çok sayıda locale bulunması yeni sistemlerin çevrildiğini kanıtlamaz.
5. **İşletim:** sürümlü patch/manifest ve geri dönüş, DB yedek + ayrı restore tatbikatı,
   ölçülebilir core readiness, log/ölçüm/alarm, yetki ayrımı, güvenli dağıtım config'i.
   Asset kaynağı ve dağıtım izinleri teslim manifest'inde izlenir.
6. **Yük ve kapalı beta:** eşzamanlı oyuncu hedefi ve gecikme bütçesi belirlenir;
   game tick, DB kuyrukları, login, pazar, çoklu core, mob/instance yükü ve restart
   ölçülür. Kapalı beta verisi olmadan "global büyük kitleye hazır" ilan edilmez.

Windows yerel oyun testi geliştirme hedefidir; global barındırma/topoloji ve
kapasite seçimi ayrı ölçüm gerektirir. Linux CI derlemesi tek başına işletim/yük
kanıtı değildir. Claude review kullanıcı isteğiyle son turda; faz kabulü ve
kullanıcının merge kararı ayrı tutulur.
