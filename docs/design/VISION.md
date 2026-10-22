# M2DEV Vizyonu — Esinlen, farklılaş, daha iyisini yap

## Kimlik
8 Ekim büyük revizyon kararı: ücretli servis/asset/özellik eklenmez; mağaza
güç satmaz. Aşağıdaki kozmetik/konfor mağazası referansı ücretli satış izni değildir.
Güncel kapsam ve sıra: [Büyük Revizyon Planı](OVERHAUL_PLAN.md).
PvE odaklı, build ve keşif temelli modern bir Metin2. Oyuncu "kim daha çok grind yaptı" ile değil, **"kim daha iyi build kurdu ve daha zor içeriği nasıl çözdü"** ile ilerler. PvP yok.

## Rakiplerin ortak sorunları → bizim cevabımız
| Sorun (Nihor / Celestial / Origins ve genel pserver) | Bizim cevabımız |
|---|---|
| Pay-to-win, güç satan item shop | Mağaza yalnızca kozmetik ve konfor (kalıcı güç satılmaz). Güç yalnız oyun içinde kazanılır. |
| Sonsuz grind (Celestial 300+2000 Paragon+25 Prestige) | Tavanlı ilerleme: Lv300 → Paragon 1000 → Yıldız Haritası seçimleri. Prestige/sıfırlama yok. Sonrası yatay: build çeşitliliği, zor içerik, koleksiyon, kozmetik. |
| Yüksek rate → 48 saatte full gear → enflasyon → sunucu ölür | Rate'ler değil **zaman/kaynak bütçesi** tasarlanır; her ana para birimi için ölçülen kaynak/yutak dengesi (`tools/economy_sim.py`). Haftalık ekonomi raporu; yang yutakları: yükseltme, pazar vergisi, kozmetik zanaat, onarım, yazıt kalemi. |
| Saf RNG (Nihor amblem roll'ları değiştirilemez, kürelerle kumar) | **Hedeflenebilir RNG**: Roll İnceltme (tek satır), kilit küresi, Last Epoch'taki "dövme potansiyeli" benzeri **eşya bütçesi** — her zanaat işlemi bütçeden düşer, kötü sonuç bile ilerleme sayılır; kopyalar besleme ile değer kazanır. |
| Rastgeleleştirilmiş, kimliksiz eşyalar | Benzersiz eşyaların **sabit kimlik statları** var (Diablo 4 2026 dersi); rastgelelik yalnızca yan satırlarda. Okunabilir tooltip, Shift ile formül/kaynak gösterimi. |
| Oynanmayan "ölü" build'ler (Nihor'da Okçu Yağmuru, Zihinsel Diken) | Her ekol en az bir içerik türünde (alan temizleme / tek hedef / metin / portal) en iyisidir; `tools/emblem_sim.py` ile ölçülür. Sıfırlama ucuz → deneme teşvik edilir. |
| Bineğin işe yaramaması (Nihor: "binekte oynama") | Binek bir hareket/rota sistemi: haritalar arası hız, toplama, keşif; savaşta ceza yok. |
| Geç başlayan yetişemez | **Yetişme mekaniği**: sunucu ortalamasının altındaki oyuncuya kademeli EXP/materyal bonusu; hesap genelinde açılan kolaylıklar (ikinci karakter hızlı). |
| Endgame tek döngü (portal spam) | Endgame **ağı**: Kadim Geçitler'de modifikatörlü harita seçimi (PoE atlas / Last Epoch monolit fikri), haftalık dönen mutatörler, kişisel/parti PvE sıralamaları, zirve boss'ları, koleksiyon/kozmetik hedefleri. |
| Oyun dışına bağımlılık (Nihor: log dosyasını web'e yükle) | Her şey oyun içinde: canlı loot analizi, wiki, simülatör, build planlayıcı, pazar fiyat geçmişi. |
| Karmaşık ve eski arayüz | Modern UI (UI-00…06 hattı), tutarlı tasarım dili, ölçeklenebilir pencereler, gamepad/kısayol desteği. |
| Lansmandan sonra içerik akışı durur | Ölçülebilir içerik takvimi; her sezon yeni geçit mutatörleri, ekol dengeleri ve kozmetik hedefler — karakterler kalıcı. |

## Diğer oyunlardan alınan ve uyarlanan fikirler
- **Last Epoch:** eşya zanaat bütçesi, deterministik hedefleme, loot filtresi.
- **Path of Exile 2:** oyuncu ekonomisi ve para birimi olarak zanaat malzemeleri; harita/atlas tipi endgame seçimleri.
- **Diablo 4:** okunabilir loot, sabit kimlikli benzersizler, sezon yolculuğu (ücretsiz).
- **Warframe / Last Epoch:** hesap genelinde kalıcı ilerleme ve kozmetik koleksiyon.
- **Lost Ark / Destiny 2:** haftalık sınırlı zirve içerikleri (oyuncuyu zorla günde 10 saat tutmadan).
- **FFXIV:** kişisel ev/odalar, kozmetik ve gardırop kültürü, yeni oyuncuya saygılı tasarım.
- **Albion Online:** malzeme ekonomisinin oyunculardan aktığı, yerel üretim/zanaat rolleri.

## Tasarım ölçütleri (her görev ve review bunlara bakar)
1. **Farklı ve daha iyi mi?** Nihor/Celestial/Origins'te birebir aynı isim, sayı, görsel veya akış yok. Mekanik esinlenmesi serbest; belge "Farkımız / neden daha iyi" bölümünü taşır.
2. **Daha iyi mi?** Rakibin bilinen bir sorununu çözüyor mu (tabloya bak)?
3. **Hedeflenebilir mi?** Oyuncu emeği her zaman ilerlemeye dönüşüyor mu (boşa giden RNG yok)?
4. **Tavanlı mı?** Gücün üst sınırı ve ekonomik etkisi ölçülmüş mü?
5. **Okunabilir mi?** Oyuncu ne aldığını ve nedenini oyunun içinde anlayabiliyor mu?
6. **Adil mi?** Para ile güç satın alınamıyor; geç başlayan yetişebiliyor.
7. **Güvenli mi?** Sunucu otoriter, atomik, dupe/taşma korumalı (CLAUDE.md).
