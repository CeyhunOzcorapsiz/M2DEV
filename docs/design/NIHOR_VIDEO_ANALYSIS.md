# Nihor kayıt analizi ve M2DEV tasarım kararları

8 Ekim 2026. Kaynak: kullanıcının yerel oyun kaydı. Bu belge gözlemi tasarım
önerisinden ayırır; uygulamanın veya rakibe üstünlüğün tamamlandığını iddia etmez.
[Vizyon](VISION.md), [özgünlük sözleşmesi](../DESIGN_DIFFERENTIATION.md) ve
[uygulama görevleri](../tasks/design-01-nihor-video-modernization.md) birlikte okunur.

## Kaynak ve inceleme yöntemi

- Dosya: `Nihor2 - Chronicles of Jinteia 2026-10-08 17-27-34.mp4`.
- Yer: kullanıcının `C:\Users\Ceyhun\Desktop\M2DEV` klasörü; dosya değiştirilmedi.
- SHA256: `CE59744DC5C15F2647EB55CB11316BA314C7E956D40886C58C6DD2D11E740D83`.
- Süre: 179,6024 saniye; görüntü 1920×1020, 60 FPS; dosya 222.787.414 byte.
- FFmpeg ile saniyede bir örnek: 180 kare, dokuz zaman etiketli temas tablosu.
  Bütün tablolar gözle incelendi; aşağıdaki ana ekranlar ayrıca büyük karelerde okundu.
- Seçilmiş altı kanıt karesi [reference/nihor-video](../reference/nihor-video/)
  altında. Bunlar referanstır, oyunda kullanılacak asset değildir.
- Ses izi var; bu tur konuşma dökümü yapılmadı. Bir saniyeden kısa geçişler veya
  tooltip'ler örneklemde kaçabilir. Ekran dışı davranışlar doğrulanmış sayılmaz.
- Kayıt şehirde ekran gezintisidir. Boss savaşı, rün teklif seçimi, gerçek craft
  sonucu, satın alma, claim veya sefer tamamlanması gösterilmiyor. Sunucu kodu,
  atomiklik, drop oranı, ekonominin dengesi ve bütün özelliklerin varlığı buradan çıkarılamaz.

Örnekleme yeniden üretimi: `ffmpeg -i <kayit.mp4> -vf fps=1,scale=1280:-1
-q:v 3 frame-%03d.jpg`. Kare numarası 1 tabanlıdır; etiketler yaklaşık zamandır.
Küçük yazı için özgün çözünürlükte tekrar kare çıkarılmalıdır.

## Zaman çizelgesi: görülen ekran → M2DEV karşılığı

| Yaklaşık zaman | Doğrudan gözlem | Sorun / fırsat (tasarım değerlendirmesi) | M2DEV kararı ve sahibi |
|---|---|---|---|
| 00:00–00:08 | Sağda ekipman, çok sayfalı envanter ve ayrı Upgrade Items çantası; simgelerden oluşan sistem şeridi | Küçük simgeler yeni oyuncuya işlevi anlatmıyor; ayrı çantalar odağı bölüyor | UI-01: birleşik eşya araması, isimli kategori, güvenli kilit ve kaynak bağlantısı; taşıma protokolü değişirse kritik |
| 00:09–00:15 | Crafting Bench: workpiece, 1–5 / 6–7 / 8 bantları, tarifler ve çoklu switchbot kutuları; hedef efsun/değer, start ve harcama sayaçları | Güçlü hedefleme var; ilk bakışta çok fazla kavram, boş çalışma alanı ve ayar | FAZ 4: Hedefle → İncele → Onayla; satır/bütçe/maliyet/sonuç aynı görünümde; limitli batch, işlem günlüğü |
| 00:26–00:59 | Crafting: kategori sayıları, arama, craftable filtresi, favori yıldızları, isim/maliyet sıralama; anahtar, ekipman, pet, portal, sigil, emblem tarifleri | Merkezi tarif erişimi iyi; sağ alan seçimsizken boş | FAZ 4/12: tarif kartında eksik/eldeki malzeme ve kaynak; sabitle → içerik rehberi → craft; sunucu config'i tek kaynak |
| 01:00–01:14 | Prophecies: yedi slotlu shelf, level/XP, rarity yüzdeleri, lapis, target seçimi, reserve/max-per-run, Auto/Gamba/Log | Maliyet/olasılık görünmesi iyi; otomatik tekrar ve ayrı hedef ayarı açıklama yükünü artırıyor | FAZ 8: Rota Sözleşmeleri; seçilmiş içerik ailesine kalıcı iki teklif, açık ödünleşim, kalan hedef ve tek ödül; kör auto-roll eklenmez |
| 01:16–01:24 | Highscores: zindan, difficulty, best times, solo ve sınıf filtresi; kendi sıra satırı | PvE uzmanlaşması görünür; tek zaman metriği build bağlamını açıklamıyor | FAZ 9/12: kişisel rekor + eşdeğer kurallı sınıf/parti ligleri; sezon/config sürümü, giriş sayısı ve build özeti; PvP yok |
| 01:27–01:31 | Costume Book: sınıf/ekol sekmeleri, beceri × kozmetik matrisi, All/Owned/Missing; play/stop/rotate/zoom/grade kontrolleri | Edinme ve önizleme tek yerde; büyük matris ve boş önizleme başlangıcı | UI-05/FAZ 12: Görünüm Arşivi; 3D/efekt önizleme, kazanım kaynağı, favori set ve koleksiyon ilerlemesi; kozmetik güç vermez |
| 01:32–01:34 | Costume adlı küçük pencere, slotlar | Slotların veri anlamı bu örneklemde okunmadı | UI-05: isimli slot/uyumsuzluk; kapsam ancak mevcut istemci veri sözleşmesiyle doğrulanır |
| 01:35–01:43 | Emblem Inventory: altı skill emblem, kilitli support yuvaları, üç Quick Swap save, Skill/Aura/Ghost sekmeleri | Hızlı set erişimi iyi; değişen beceri, rezonans ve bedel ana panelde görünmüyor | FAZ 5/6: Build Atölyesi; çekirdek/destek ayrımı, önce/sonra beceri, Tempo/ısı/SP ve rezonans; taslak karşılaştırma, sunucuda güvenli set değişimi |
| 01:44–01:47 | Pet-Equipment: artefakt yuvaları, loot filter, Status/Equipment/Auto Potion | Pet hizmetleri dağılıyor; kilit nedenini bulmak zor | FAZ 7: Yoldaş Merkezi; stat/rol/ekipman/toplama görünümü ve her kilitte sebep; potion koşulları sunucuda |
| 01:48–01:53 | Search: kategori, efsun ve fiyat filtreleri; Search/My Listings/My History; ilan zamanı, adet, fiyat ve Buy | Kapsamlı filtre var; toplam/birim fiyat ve ilanın geçerliliği işlem öncesi kritik | FAZ 1 + UI: Pazar Aynası; kayıtlı arama, eşya karşılaştırma, birim/toplam ayrımı, server quote ve tekrar işlem koruması |
| 02:01–02:07 | Userpanel: Citys/Level-Maps/Farm-Maps/Dungeons/Other Maps; görsel önizleme, Channel, Teleport ve hotkey | Kategori erişimi iyi; neden gidileceği ve engeller ayrı bilgi gerektiriyor | FAZ 2/UI-03: Keşif Haritası; hedef materyal/build parçasına göre rota, giriş sebebi ve eksik koşul; favori, kanal, çakışmasız hotkey |
| 02:08–02:11 | Jinteia Pet System: Combat/Mastery/Skills, stat puanları ve maliyet; yan Pet Stats/Mastery/Expeditions; evrim ve specialization | Seçenekler zengin; puan tablosu rol değişikliğinin etkisini açıklamıyor | FAZ 7/11: rol odaklı pet yolları, önce/sonra etki ve maliyet; node sayısı kopyalanmaz; sefer önizlemesi/tek claim |
| 02:15–02:31 | Daily Quests: boss/hunt/collect/other kartları, teklif/reroll/chosen sayaçları, görev listesi, weekly quest, daily bonus, reputation shop ve Claim all | Kartlar anlaşılır; geniş seçimsiz orta panel ve farklı reset sayaçları | FAZ 2/9/12: Yolculuk Panosu; oyuncu süresine göre seçilebilir hedefler, haftalık telafi, açık reset, pin ve kaynak zinciri; güç satan mağaza yok |
| 02:21–02:28 | Loot Tracker: mini/money/compact/history/snapshot/start, süre, yang/EXP/shard saatlik sayaçları | Oyuncu verimliliği oyun içinde görülebiliyor; bağımsız pencere sayısı artıyor | FAZ 12/UI-02: Seans Özeti; sessiz HUD chip'i, kaynak bazlı sonuç, kayıtlı aynı-süre karşılaştırması; ölçüm/tahmin ayrı |
| 02:34–02:58 | Options: Game/Video/Audio/Interface/Controls; isim/pet/shop görünürlüğü, gölge/efektler/LOD, damage/drop görünümü, DPS Meter/Combo UI, tuş eşlemeleri | Seçenek derinliği iyi; alt sekme/scroll keşfi zor, ayarlar arasında arama yok | UI-04: aranabilir ayarlar, etkisi/restart etiketi, geri alma, profiller ve çakışma çözümü; desteklenmeyen render seçeneği sunulmaz |

Kayıttaki FPS göstergesi yaklaşık 14–19 aralığında değişiyor. Kayıt, donanım,
ayarlar ve sahne yükü ayrıştırılmadığı için bu Nihor benchmark'ı değildir.
M2DEV FPS hedefi aynı donanım/aynı sahnede kendi önce/sonra ölçümüyle belirlenir.

## Farklılaşma: özellik sayısından bağlı oyuncu akışına

1. **Hedef ağı:** oyuncu bir mühür, pet artefaktı veya tarif seçer; eksik malzeme
   kartından kaynak içeriği, giriş şartı, rota ve wiki açılır. HUD en fazla üç
   sabit hedef gösterir. Bu gezinme ilk dilimde salt okunur; sunucu aksiyonu
   yine kendi tipli paketinde ve kendi fazında uygulanır.
2. **Build Atölyesi:** çekirdek ve destekler düz güç yığınına dönüşmez.
   Kızıl Tempo/Rüzgâr Çemberi/Sismik Yankı/Diken Nöbeti bedelleri korunur.
   Setler isimli; eksik item, uyumsuzluk, cooldown ve bekleyen DB işlemi açık.
   Tahmini DPS ile gerçek seans ölçümü farklı etiketlidir; eksik hesap bilinmiyor yazılır.
3. **Zanaat Rotası:** hedef satır, kalan zanaat bütçesi, sabit kimlik statları,
   olası sonuç aralığı ve sarf maliyeti tek onayda. Başarısız craft'ın bütçe ve
   ilerleme etkisi tanımlanır. Craft + yang + item tüketimi tek atomik operasyon.
4. **Rota Sözleşmeleri:** kehanet havuzunun otomatik döndürülmesi yerine oyuncu
   amaç seçer ve kalıcı iki tekliften karar verir. Sunucu relog/timeout'ta aynı
   teklifleri döndürür. Süre, iptal, harcama ve ödül kuralları uygulanmadan açılmaz.
5. **Yoldaş rolleri:** toplama/keşif/boss yardımı arasında okunabilir seçim;
   aynı build'e bütün bonusların zorunlu olduğu dev ağaç yok. Stat/reset maliyeti
   ve sefer kazanımı ayrı; pet olmadan ana PvE içeriklerine giriş engellenmez.
6. **Görünüm Arşivi:** beceri efekti/kostüm/binek koleksiyonu, kaynak ve önizleme.
   Koleksiyon setleri görseldir; mağaza veya kozmetik setinden kalıcı savaş gücü gelmez.
7. **Yolculuk Panosu:** hedef ve içerik çeşitliliği ödüllendirilir; zorunlu günlük
   uzun grind yerine haftalık telafi. Kesin süre/limit/ödül ekonomi simülasyonundan
   çıkar; Nihor'daki sayı, isim ve XP çizelgesi alınmaz.

## UI tasarım şartnamesi

Mevcut [tokenlar](modern-ui-tokens.json) başlangıçtır: grafit yüzey, mat altın ana
aksiyon, açık metin. Yeni ekranlar için ayrı renk/doku dili icat edilmez.

- Ana gezinme dört amaç: **Karakter & Build / Keşif & Görevler / Zanaat & Pazar /
  Koleksiyon & Yoldaş**. İlk prototipte sistem araması ve favoriler; eski toolbar
  kısayolları fallback'te korunur. Yeni bir kısayol sabitlenmeden kayıtlı tuşlarla çakışma denetlenir.
- Her ekranda bir ana işlem, bir geri/kapat yolu. Geniş ekranda liste + detay;
  dar ekranda detay sırayla açılır. Boş detay alanı örnek görev/başlangıç açıklaması
  gösterir; rastgele seçili item üzerinden ücretli işlem başlatmaz.
- Prototip hedefi: 8 birim boşluk ritmi, 28–32 px ana kontrol yüksekliği,
  14–16 px ana metin. Bunlar native font/DPI/bounds testine tabi tasarım hedefi;
  şu anki 24 px buton ve Tahoma:12 runtime kendiliğinden değiştirilmiş sayılmaz.
- Önce metin ve hitbox ölçeği; 100/125/150% seçenekleri ancak mouse picking,
  tooltip, clip ve texture testi geçince açılır. Küçük çözünürlükte taşan UI yerine
  scroll/katlanma kullanılır. 1024×768 alt sınır, 1280×720 ve 1920×1080 kabul sahneleri.
- Normal/hover/basılı/pasif/seçili/focus/bekliyor/hata durumları aynı bileşende.
  Pasif işlemde kilit sebebi ve çözüm bağlantısı; sunucu yanıtı beklerken ikinci
  tüketim engeli. Tooltip tek bilgi kaynağı değildir; önemli maliyet panelde görünür.
- Eşya tooltip'i üç katman: kimlik ve ana etki → değişen/sabit efsunlar → Shift
  ile kaynak/formül/üst sınır. Karşılaştırma eşdeğer bağlam ve gerçek veri kullanır.
- Boss uyarısı, çekirdek kaynağı ve can bilgisi savaşta kalıcı önceliktir.
  Efekt yoğunluğu ayarı kozmetik efektleri azaltır; ölümcül telegraph silinmez.
  Bu kayıt boss telegraph örneği vermedi: sözleşme M2DEV tasarım önerisidir.
- Renk + simge + metin birlikte. Kontrast, font ve okunabilirlik gerçek texture
  üzerinde ölçülür; mevcut videodan WCAG geçti sonucu çıkarılmaz. Uzun TR/EN ve
  ileride DE metinlerde wrap/elide; önemli stat/maliyet elide edilmez.
- Gecikme/boş sonuç/yenileniyor/yanlış config/bağlantı kesildi durumları tasarlanır.
  İstemci config CRC uyumsuzsa işlem sınırı ve açık hata vardır; eski veriyi güncel diye göstermez.
- Bildirimler tek merkezde; chat savaşta pazar ilanıyla zorunlu olarak dolmaz.
  Chat, toplama ve efekt filtreleri ayrı profillerle kaydedilir.
- Grafik seçenekleri desteklenen motor setter'larına bağlanır. Profil farkı
  önizlenir; Uygula/İptal/Varsayılan, restart gereği ve başarısız kalıcılık ayrıdır.
  Tuş eşleme ile otomatik oyun oynayan makro aynı kapsam değildir.

## Teknik ve teslim sınırları

Yeni sistemler ENABLE flag altında; CG/GC sürüm/boyut uyumu, sabit genişlikli
tipler, sahiplik/antiflag/cooldown doğrulaması ve async DB kuralları geçerlidir.
UI'da olumlu sonuç yalnız sunucu cevabıyla gelir. Catalog/wikide sunucu config'i
otoriter; müşterinin gönderdiği maliyet/ödül/geçen süre kullanılmaz.

Bu belge için migration, yeni paket, runtime deploy veya oyun asset üretimi yok.
Gözlenen tarif kategorisi sayıları, slot adedi ve rakip maliyetleri denge hedefi
değildir. İlerleme tavanı, PvE ve mağaza adaleti VISION.md ile sınırlıdır.
İsimler burada çalışma adıdır; final locale ve görsel tasarım review'unda sabitlenir.
