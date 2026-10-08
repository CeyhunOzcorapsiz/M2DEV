# DESIGN-01 — Video kaynaklı özgün sistem ve UI uygulama işleri

Durum: Analiz ve plan; hiçbir oyun görevi bu belgeyle tamamlanmış sayılmaz.
Kaynak: [zaman damgalı video analizi](../design/NIHOR_VIDEO_ANALYSIS.md).
Yetkili ölçüt: [VISION.md](../design/VISION.md).
Bu bir plan PR'ıdır; aşağıdaki faz uygulamalarını tek PR'da birleştirmez.

## Yürütme sırası ve PR sınıfı

Mevcut UI-01–06 zinciri önceki PR merge edildikçe güncel main'e taşınır.
Bu belge mevcut PR'ların testini/merge kapısını atlamaz. UI-00 temelinin üzerine
ilk bağımsız dilim **NAV-01 salt okunur gezinme prototipi**; sonra mevcut fazlarda
ilgili doğrulanmış veriyle ekranlar geliştirilir. Gelecekteki sayılar/ödüller ve
protokol tasarımı Claude kritik review'ına sunulur.

| İş | Uygulama sahibi / bağımlılık | PR sınıfı | Teslim |
|---|---|---|---|
| NAV-01 | UI-00 merge + mevcut ekran kayıtları | UI; paket/mutation eklenmezse düşük risk | Sistem araması, dört amaç grubu, favori ve eski toolbar fallback |
| ITEM-02 | UI-01; eşya veri sözleşmesi | UI; item mutasyonu varsa kritik | Birleşik arama, tooltip katmanları, karşılaştırma, güvenli eşya kilidi |
| CRAFT-04 | FAZ 1 atomik işlem + FAZ 4 schema | Kritik | Zanaat bütçesi, hedef satır, tarif/kaynak zinciri ve limitli switchbot |
| BUILD-05 | FAZ 3/4 → FAZ 5, ardından FAZ 7 → 6 | Kritik | Çekirdek/destek, kaynak HUD, isimli loadout ve kalıcı rün teklifleri |
| COMPANION-07 | FAZ 3 → 7; sefer için FAZ 9 → 11 | Kritik | Rol odaklı yoldaş, stat/ekipman/toplama ve sefer entegrasyonu |
| ROUTE-02 | FAZ 2; zindan aksiyonu için UI-03/FAZ 9 | CG/GC veya ödül varsa kritik | Materyal hedefinden rota, açık giriş kapısı, çakışmasız kısayol |
| CONTRACT-08 | FAZ 5/7 → 8 | Kritik | İçerik ailesi → kalıcı iki teklif → koşul → tek ödül |
| JOURNEY-09 | FAZ 2/9 ve ödül altyapısı | Kritik | Günlük/haftalık seçimler, telafi, açık reset ve HUD pin |
| STYLE-12 | UI-05/FAZ 12; motor preview desteği | Salt UI düşük risk; item sahiplik akışı kritik | Kozmetik koleksiyon, kaynak, önizleme; kalıcı güç bonusu yok |
| OBSERVE-12 | FAZ 9/12; sunucu sonuçları ve ekonomi | Paket/ödül/DB varsa kritik | Kişisel PvE rekoru ve güvenilir Seans Özeti |
| SETTINGS-04 | UI-04 → UI-06; desteklenen motor API'leri | UI; yeni protokol eklenmezse düşük risk | Aranabilir ayarlar, değişim özeti, rollback, profil ve hotkey |

## NAV-01 — Oyuncu hedefinden gezinme

**İş:** önce mevcut, açılabilir ekranlarla liste/arama/favori prototipi.
Olmayan sistemi varmış gibi etkin göstermeme; planlı özellik açıklaması ayrı.
Yeni iş kodu, ekonomi veya pazar işlemi bu dilime eklenmez.

**Kabul:**

- [ ] Karakter & Build, Keşif & Görevler, Zanaat & Pazar, Koleksiyon & Yoldaş
  grupları ve arama aynı ekran kayıt tablosunu kullanır.
- [ ] Envanterden mevcut sisteme erişim en fazla iki tıklama; tooltip/kısayol
  gerçek kayıtla eşleşir. Arama TR/EN isim ve alias'ta aynı hedefi bulur.
- [ ] ESC ve focus geri döner; chat'e yazarken sistem araması kısayolu tetiklenmez.
- [ ] ENABLE_MODERN_UI kapalıyken legacy toolbar çalışır; yeni flag gerekiyorsa
  açık/kapalı build ve Python app sabiti birlikte doğrulanır.

**Elle test:** I/F11/ESC, Türkçe arama, boş sonuç, favori sil/ekle, kilitli/planlı
sistem, çözünürlük değişimi, chat focus, relog ve flag kapalı.

## ITEM-02 / CRAFT-04 — Eşya ve zanaat

**Kabul:**

- [ ] Tooltip sabit kimlik statı, değişen satır, slot/bütçe ve kaynağı ayırır;
  yeni eşya verisi yoksa mevcut veriden yapılamayan tahmini göstermez.
- [ ] Tarif/eldeki/eksik/maliyet aynı görünümde; eksik malzemeden ilgili içerik
  rehberine gidilir. Config sürümü aynı kaynakta üretilir.
- [ ] Switchbot/craft başlamadan hedef satır, sarf, yang ve deneme bütçesi görünür;
  hedefe ulaşınca veya bütçe bitince durur. Pause/cancel sonucu sunucuda tanımlıdır.
- [ ] İstek tekrarı, maliyet, item değiştirme ve DB failure tek atomik sonuç verir;
  etkilenen satır doğrulanmadan ödül veya item verilmez. Ana thread ağır SQL beklemez.

**Elle test:** kilitli/equipped/traded item, dolu çanta, son sarf, eşzamanlı
pazar/craft, tekrar operation ID, DB timeout/restart; aynı hedefte budget 0/1/tavan,
uzun efsun adı ve ekran kenarında tooltip. Sunucu akışları kritik review bekler.

## BUILD-05 / COMPANION-07 — Anlaşılır build kararları

**Kabul:**

- [ ] Tek aktif çekirdek ve destek kuralları, rezonans, bedel ve geçerli hedefler
  aynı config'ten görünür. Loadout karşılaştırması gerçek item setini esas alır.
- [ ] Savaş/cooldown/eksik item/bekleyen transaction halinde set değiştirme nedeni
  açıklanır; sunucu kabul etmeden yeni güç uygulanmaz. Bonus iki kez hesaplanmaz.
- [ ] Rünlerin kalıcı iki teklifi relog/timeout/repeated request ile yenilenmez;
  seçilen fayda ve bedel UI'da aynıdır. Bu akış videoda görülmedi; mevcut özgünlük
  sözleşmesinden gelir.
- [ ] Pet ağacı rol ve bedel etrafında tasarlanır; referansın 66 düğümü ve maliyetleri
  sabit hedef değildir. Pet olmadan ana içerik erişimi korunur.
- [ ] Sefer getiri/süre/pet uygunluğu açık; tamamlanma ve claim DB'de bir kez.

**Elle test:** savaş içinde swap, tek eksik mühür, aynı set tekrar, relog/kanal,
bozuk blob, reset/yeniden puan, pet çıkarma, offline sefer bitimi/iki claim;
boss/metin/mob grubunda aynı gear/süreyle kaynak ve başarı ölçümü.

## ROUTE-02 / CONTRACT-08 / JOURNEY-09 — Hedefe yönelik içerik

**Kabul:**

- [ ] Hedef malzeme → içerik → giriş şartı → harita zinciri mevcut sunucu config'inden;
  kilit sebebi, bilet, cooldown ve parti şartı doğrudur. Chat command eklenmez.
- [ ] Sözleşme teklifleri sunucuda kalıcı; seed/config/offer/operation kimliği ve
  maliyet bağlanır. İptal/süre/reset/ödül tüketimi açık ve bir kez uygulanır.
- [ ] Görev seçimleri günlük zorunlu grind'a dönmez: haftalık telafi ve içerik
  çeşitliliği ayrı ekonomi senaryolarında ölçülür. Limitler henüz sabitlenmez.
- [ ] HUD en çok üç sabit hedef, ilerleme ve kaynak yolu gösterir; boss uyarı alanını kapatmaz.
- [ ] Ödül ve toplama ilerlemesi sunucu olayından; client zaman/kill/ödül bildirimi otorite değildir.

**Elle test:** eksik bilet, giriş sırasında cooldown, kanal değişimi, aynı boss
son vuruş yarışı, sözleşme teklifinde relog, günlük/haftalık reset sınırı,
claim-all tekrar ve DB başarısızlığı; 15/30/60 dakika içerik bütçesi karşılaştırması.

## STYLE-12 / OBSERVE-12 — Kozmetik ve ölçülebilir sonuç

**Kabul:**

- [ ] Kostüm/beceri efekti kaynağı, owned/missing ve önizleme görünür; kalıcı
  savaş bonusu veya power shop yok. Preview canlı combat/hitbox değiştirmez.
- [ ] Loot özeti seans başlangıç/bitiriş, süre, kategori ve net yangı ayırır;
  piyasa tahmini fiyatın yaşı/kaynağı görünür. Veri yoksa sıfır kazanç diye gösterilmez.
- [ ] PvE rekorları instance sonucu ile doğrulanır; solo/parti/sınıf/config/season
  bağlamı ayrılır. PvP/arena geliştirilmez; global sıralama write yolu kritik review'dır.

**Elle test:** owned/missing item, preview aç/kapat/zoom, düşük efekt modu,
boş seans/disconnect/relog, satıştan gelen yang ile drop ayrımı, aynı instance
sonucu iki kez, yanlış sınıf/season; bir saat kontrollü ölçüm ve simülasyon farkı.

## SETTINGS-04 / UI-06 — Modern görünümün gerçek kabulü

**Kabul:**

- [ ] Settings araması, dirty state, değişim özeti, Uygula/İptal/Varsayılan ve
  restart gereği; profil yalnız mevcut motor API'lerine bağlı seçenekleri değiştirir.
- [ ] UI ölçeği hitbox/clip/tooltip ile doğrulanır; 100/125/150% ancak engine desteği
  sonrası aktif. En küçük desteklenen çözünürlükte her işlem erişilebilir.
- [ ] Metin/simge/renk birlikte; TR/EN/uzun locale ve font ölçümü. Kısayol
  çakışması görünür, çözmeden kaydedilmez; gamepad araştırması mevcut engine işi olarak ayrı tutulur.
- [ ] Kozmetik efekt filtresi boss uyarılarını kapatmaz. Sahte yüksek kalite,
  işlevsiz shader veya dekoratif ayar eklenmez.
- [ ] Aynı donanım/sahne önce/sonra FPS, p95 frame süresi, texture RAM ve UI açılış
  süresi raporu vardır. İlk karşılaştırma hedefi: p95 frame süresinde %5'ten büyük
  gerileme varsa release bloklanır veya gerekçeli review yapılır; bu henüz ölçüm değildir.

**Elle test:** 1024×768/1280×720/1920×1080, uzun metin, ölçek ve font,
keyboard/focus/ESC, invalid config, restart ve rollback, şehir kalabalığı/boss
efektleri/çok UI açık sahneler, eski client ve flag kapalı.

## Plan PR'ının kabulü

- [x] Kayıt kimliği, süre ve örnekleme yöntemi yazıldı; gözlem/öneri ayrıldı.
- [x] Videoda görülen ekranlar zaman damgasıyla eşleştirildi; gösterilmeyen boss/rün
  combat ve backend doğrulanmış sayılmadı.
- [x] Yeni öneriler mevcut faz sahiplerine dağıtıldı; yeni migration numarası veya
  stacked uygulama PR'ı yaratılmadı.
- [ ] Plan PR CI yeşil; kullanıcı merge kararı.
- [ ] Her ilgili faz kendi kriterini uygular/test eder ve faz sonu review bekler.

Video analizinin bitmesi oyun fazlarının bitmesi değildir. Yeni görevlerin kabul
kutuları gerçek runtime/derleme/test kanıtı olmadan işaretlenmez.
