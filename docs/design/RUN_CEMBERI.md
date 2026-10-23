# Rün Çemberi (K29)

Durum: tasarım, 22 Ekim 2026. Kullanıcı kararı: her rünün kendi mekaniği ve motoru olacak, "+stat" eşyası olmayacak; Nihor'a benzer ama ondan kat kat iyi.

## Özet
Rün bir **mekanik parçasıdır**: bir tetiği dinler, bir etki üretir, bir **sinyal** yayar. Oyuncu 6 rünü bir çembere dizer; komşu rünler birbirinin sinyalini kullanır. Böylece oyuncu kendi mekanik zincirini kurar. Aynı 6 rün farklı dizilimde farklı oynanış verir. Ayrıca her saldırı becerisine bir **beceri rünü** takılır ve becerinin davranışını değiştirir. Rünler kullanıldıkça **uyanır** ve ikinci, sabit bir mekanik açılır. Hiçbir aşamada rastgele çekiliş yoktur.

Mühür, yemin ve rünün rolleri:

| Sistem | Rol | Örnek |
|---|---|---|
| Okul mühürü (çekirdek) | Sınıf kimliği, ana döngü | Fay Hattı: çatlak çiz, patlat |
| Yemin | Oyun tarzı koşulu | Tek Nefes: 60 sn iksir yok → hasar |
| **Rün Çemberi** | Modüler mekanik zinciri | Kritik → Kıvılcım → 3 Kıvılcımda zincir yıldırım |
| **Beceri rünü** | Tek becerinin davranışı | Tek hedefli vuruş iki hedefe bölünür |

## Rünün anatomisi
Her rün veri olarak tanımlanır (`docs/design/runes/catalog.json` → derleyici → sunucu tablosu):

| Alan | Anlam |
|---|---|
| `trigger` | Neyi dinler: `crit`, `kill`, `skill_cast`, `skill_area`, `dodge`, `block`, `hit_taken`, `resource_full`, `stage_clear`, `signal:<ad>` |
| `condition` | Ek koşul: hedef boss mu, can %X altında mı, hareket ediyor mu, iç bekleme süresi (ICD) |
| `action` | Kütüphaneden bir eylem + parametreler (aşağıda) |
| `emit` | Etki gerçekleşince yaydığı sinyal (yoksa boş) |
| `need` | Sinyal girdisi için eşik (ör. 3 Kıvılcım) |
| `awaken` | 5. seviyede eklenen ikinci mekanik (aynı alanlar) |

### Sinyaller
| Sinyal | Kaynağı (tipik) | Anlamı |
|---|---|---|
| **Kıvılcım** | Kritik vuruş | Hızlı, sık; patlayıcı rünleri besler |
| **Yankı** | Beceri kullanımı | Becerinin izi; tekrar/çekim rünlerini besler |
| **Öz** | Öldürme | Alan temizleme döngüsü |
| **Gölge** | Kaçınma, blok | Savunmadan saldırıya geçiş |
| **Nabız** | Kaynak dolması, aşama temizleme | Seyrek, güçlü; destek rünlerini besler |

### Çember kuralları
- 6 yuva bir halkadır. Yuva *i*'nin komşuları *i−1* ve *i+1*'dir; 6 ile 1 de komşudur.
- Bir rün sinyal yaydığında yalnız **komşuları** o sinyali alır. Bir rünün gerekli sinyali yoksa onu dinlemez.
- **Zincir derinliği en fazla 3:** bir olaydan doğan sinyal zinciri 3 rünü geçemez, sonsuz döngü olmaz.
- Her rünün **iç bekleme süresi** vardır, verideki değeri kullanılır.
- Çemberin ortasında **çekirdek** durur: okul mühürünün kaynağı (Tempo, Odak, Kor...). Rünler bu kaynağı okuyabilir ama harcayamaz; çekirdeğin kimliği korunur.

### Beceri rünleri
- Her saldırı becerisine 1 beceri rünü takılır. Beceri rünü sinyal yaymaz; becerinin kendisini dönüştürür (şekil, hedef sayısı, süre, tetik).
- Hüner Damgaları (K12) beceri rünlerine katılır. 6 sabit damga, ilk beceri rünü setinin "temel" sırası olur. Mevcut veriler taşınır, oyuncu kaybı yok (oyun canlı değil).

### Uyanış
- Rün, takılıyken etki gerçekleştirdikçe deneyim kazanır: 1 → 5.
- 5. seviyede ikinci mekaniği açılır (verideki `awaken`). Bu sabit, herkes için aynıdır.
- Aynı rün ikinci kez düşerse **Rün Tozu**'na dönüşür. Toz uyanış deneyimi veya atölyede belirli bir rünün tasarımı için kullanılır. Kumar yok.

## İlk set (12 rün)
Çember rünleri (9):

| Rün | Tetik / girdi | Etki | Yayar | Uyanış (Sv5) |
|---|---|---|---|---|
| **Çakmak** | Kritik vuruş | Hedefe 3 sn yanık | Kıvılcım | Yanık yayılır: ölen hedeften yakına geçer |
| **Zincir Çarpan** | 3 Kıvılcım | 3 hedefe seken yıldırım | Yankı | Seken her hedef 1 Kıvılcım geri verir (zincir başına en fazla 2) |
| **Yankı Taşı** | Beceri kullanımı (ICD 4 sn) | Becerinin %25 güçte, 0,6 sn sonra tekrarı | Yankı | Tekrar, en yakın ikinci hedefe vurur |
| **Hasat** | Öldürme | Yerde Öz küresi kalır; üstünden geçince SP | Öz | Küre 2 m içinde kendiliğinden toplanır |
| **Öz Patlaması** | 5 Öz | Çevrene patlama, küçük düşmanları iter | Nabız | İtilen düşmanlar 1,5 sn sersem (boss hariç) |
| **Sis Adımı** | Kaçınma veya blok | 1,5 sn hız; sonraki vuruş "arkadan" sayılır | Gölge | Sis bulutu: içinde kalanlara kaçınma şansı |
| **Gölge Hançer** | Gölge | Hedefin arkasına iki vuruşluk hançer | (kritikse) Kıvılcım | Hançer, hedef ölürse en yakın düşmana geçer |
| **Çekim Taşı** | Yankı | Hedef çevresindeki küçük düşmanları 2 m çeker | — | Çekilen düşmanlar 3 sn %15 fazla hasar alır |
| **Nabız Kalkanı** | Nabız | Partiye 4 sn kalkan (maks. HP %6) | — | Kalkan kırılınca saldırana geri vurur |

Beceri rünleri (3):

| Rün | Etki |
|---|---|
| **Kırık Ayna** | Tek hedefli vuruş iki hedefe bölünür, her biri %60 güç |
| **Taşkın** | Süren (kanal) beceri bittiğinde ileri doğru bir dalgaya döner |
| **Mühür Halkası** | Alan becerisi yere 4 sn halka bırakır; içindeki düşmanlar yavaşlar, halkada öldürülen her düşman 2 Öz verir |

Örnek zincir: [Çakmak]–[Zincir Çarpan]–[Çekim Taşı]
1. Kritik vuruş 1 Kıvılcım üretir.
2. 3 Kıvılcım birikince zincir yıldırım çıkar ve 1 Yankı yayılır.
3. Yankı, Çekim Taşı'nı tetikler; düşmanlar toplanır.
4. Bir sonraki alan becerisi toplanmış kalabalığa vurur.

Aynı rünler [Çekim Taşı]–[Çakmak]–[Zincir Çarpan] dizilince çekim, yıldırıma bağlanmaz. Dizilim karardır.

## Edinme ve ekonomi
- **Kaynak (yayımlanan oranlar, `Rune::Drops`):**

  | Yer | Çember rünü | Beceri rünü |
  |---|---:|---:|
  | Açık dünya boss'u / kral | %5 / %10 | — |
  | Zindandaki her canavar | %1 | — |
  | Normal zindan boss'u | %20 | — |
  | Usta zindan boss'u | %20 | %15 |
  | Efsane zindan boss'u | %30 | %25 |
  | Zindan kralı | boss oranının iki katı | iki katı |

  - Metin taşlarından rün düşmez. Hangi rünün düştüğü katalogdaki rünler arasında eşit dağılır.
  - Düşmeler normal düşme listesine girer; sahiplik, parti ve temel toplama kuralları geçerlidir. Yerden alınan rün mühür kasasına gider.
  - **Kopya → toz:** düşen rün katilde zaten varsa (kasada, takılı veya çantada) onun yerine **Rün Tozu** düşer: çember rünü 5, beceri rünü 8 toz. Toz da normal düşmedir; partide başkası alabilir.
- **Rün Atölyesi** (Rün Çemberi penceresinde "Atölye" sekmesi):
  - **Tasarım:** katalogdan istenen rün sabit bedelle yapılır: çember rünü 30, beceri rünü 50 toz. Zar yok; yeni rün mühür kasasına girer.
  - **Besleme:** takılı bir çember rününe toz verilir; 1 toz = 4 uyanış deneyimi. Bir tıklama 10 toz verir. Sunucu yalnız uyanışa (Sv5) yetecek kadarını harcar; uyanmış rüne toz verilmez. Beslenen rün bağlanır (K21).
  - Sunucu kuralları: savaşta (son 5 sn), ticarette, depo veya pazar açıkken ve görev çalışırken işlem yapılmaz. Harcanacak toz yalnız çantadaki kilitsiz, ticarette olmayan ve pazarda satılmayan yığınlardan sayılır. Toz ya tamamen harcanır ya hiç; kasada yer yoksa tasarım reddedilir.
  - Sayılar `common/rune_rules.h` (`DustPerDuplicate`, `DesignCost`, `XpPerDust`) içinde, birim testli.
  - Faz B'de atölye merkez şehirdeki rün atölyesi NPC'sine bağlanır (mesafe kontrolüyle).
- **Ekonomi:**
  - Rün ham haliyle ticarete açıktır; uyanış deneyimi aldığında bağlanır (K21: emek bağlı).
  - Rün Tozu tek tükenme kanalıdır: atölyede tasarım ve uyanış. Toz ticarete açıktır.
- **Vnum aralığı:** 300000–300999 rün eşyaları (K31); Rün Tozu 300900. Uyanış deneyimi `socket0`'da, bağlılık `socket1`'de tutulur.

## Motor mimarisi (sunucu)
1. **Veri → tablo:**
   - `docs/design/runes/catalog.json` tek kaynaktır.
   - `tools/emblem/compile_runes.py` doğrular (alanlar, eşikler, sinyal adları, derinlik) ve `m2dev-server-src/src/common/rune_table.h`'ı üretir.
   - Çalışma anında JSON okunmaz; tablo derlemede sabitlenir, review'da diff olarak görünür.
2. **Eylem kütüphanesi** (`game/rune_actions.cpp`):
   - `Damage(shape, coef)` (shape = tek / koni / çizgi / daire), `Chain(n, range)`, `Repeat(delay, coef)`, `Pull(radius)`, `Push(radius)`, `Slow(pct, sec)`, `Stun(sec)`, `Burn(sec)`, `Shield(pct, sec)`, `Orb(kind)`, `Ring(sec)`.
   - Mühür motorundaki `Hit`, `ForTargets`, `Slow/Stun`, geometri yardımcıları ve `Field/Event` yapıları buraya taşınır ve iki motor ortak kullanır.
3. **Tetik dağıtımı** (`game/rune_engine.cpp`): mevcut kancalara ek olarak:
   - `OnKill`: ölüm noktasında, katil oyuncu için.
   - `OnCrit`: kritik bayrağı hasar yoluna taşınır.
   - `OnDodge` / `OnBlock`: kaçınma ve blok sonucu.
   - `OnResourceFull`: çekirdek kaynağı dolunca.
   - Vuruş başı: çok vuruşlu becerilerde her vuruş için.
4. **Durum:** oyuncu başına 6 yuva × {sinyal sayaçları, ICD bitişi, seviye, deneyim}. Motor hasarı motoru tekrar tetiklemez (mevcut `m_guard` kuralı).
5. **Protokol:**
   - `GC_RUNE_STATE`: yuva başına sayaç, ICD ve seviye; değiştikçe, en fazla 4/sn.
   - `GC_RUNE_FX`: efekt kimliği + konum.
   - İstemci yalnız gösterir; tüm hesap sunucuda.
6. **Kalıcılık:** rün eşyaları ayrı bir pencerede tutulur (mühür kasası gibi). Çember dizilimi `player_rune_circle` tablosunda (migration), 3 hazır düzen.
7. **Test:**
   - `tools/emblem_sim.py` → `tools/rune_sim.py`.
   - Her rün için tetik → etki → sinyal birim testi; derinlik sınırı ve ICD testleri.
   - CLAUDE.md kriterleri: relog/kanal geçişinde durum, blob uzunluğu, dupe (rün takma/çıkarma yarışı).

## Arayüz
- **Rün Çemberi penceresi:**
  - Ortada çekirdek, çevresinde 6 yuva.
  - Bağlı komşular arasında ışıklı çizgi; sinyal türüne göre renk.
  - Rün kartı: tetik → etki → yayar; uyanış önizlemesi.
  - Sağda rün çantası (arama, filtre), altta 3 hazır düzen.
- **Savaş göstergesi:** 6 küçük rün simgesi; sinyal sayacı ve ICD halkası.
- **Beceri penceresi:** her saldırı becerisinin yanında beceri rünü yuvası.

## Farkımız / neden daha iyi
| Rakipte | Bizde |
|---|---|
| Rün bir beceriye **rastgele bir pasif** ekler (bekleme %, mana %, hasar %) | Rün bir **mekanik**: tetik + etki + sinyal; rastgele hiçbir şey yok |
| Amblem bir beceriyi sabit dönüştürür, seçim yalnız "hangi amblem" | Dönüşüm **beceri rünüyle**; asıl derinlik **dizilimde** (komşuluk zinciri). 6 rünle onlarca farklı oynanış |
| Rün/aura sandıklardan, tekrar roll'larla | Zindandan yayımlanmış oranlarla; kopyalar toza dönüşür, toz hedefli tasarım yapar |
| Kopya eşya çöp olur veya yeniden zar atılır | Her kopya ilerlemeye döner: ya istenen rünün tasarımı ya uyanış deneyimi; bedeller sabit ve yazılı |
| Güç = sayı | Güç = zincir kurma becerisi; okunur efektler, savaş göstergesi |

## Açık sorular
- Beceri rünü yuvaları becerinin seviyesiyle mi açılsın, yoksa hepsi baştan mı açık? Öneri: hepsi açık, sadeleştirme.
- PvE dengesi: zincir yıldırım ve tekrar hasarları `rune_sim.py` ile mühür çekirdeğinin %35'ini geçmemeli (öneri).
