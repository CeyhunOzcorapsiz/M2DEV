# M2DEV — özgün PvE oynanış sözleşmesi

12 Ekim 2026: [Issue #21 K9–K19](design/OVERHAUL_DECISIONS.md) eski çelişen mekanikleri iptal eder; bu belgedeki eski aura/ruh/rün/ekol tanımları tarihsel referanstır. Güncel zindan süreleri K17, kişisel VFX son K19 yorumudur.
8 Ekim 2026. Kullanıcı yönü: Nihor'un kopyası yerine farklı ve daha iyi bir
oyun. Bu belge MASTER_PLAN kapsamını ayrıntılandırır; yeni sistemlerin çalıştığı
veya Nihor'dan ölçülmüş olarak üstün olduğu anlamına gelmez.

## İncelenen kaynak ve sınır

Yerel `Nihor2 - Chronicles of Jinteia` klasöründeki 261 dosyanın uzantıları
taranmıştır: 50 `.jinteia`, 58 `.pak`, EXE/DLL ve görseller/config dosyaları.
`.cpp/.h/.hpp/.c/.py/.lua/.quest/.sql` kaynak dosyası bulunmadı. Nihor sunucu
kodu okunmuş sayılmaz. Mekanik incelemesi [wiki arşivi](reference/nihor2_site_dump.md)
ve [yerel rehber](reference/REHBER_DATA_YEDEK.md) üzerinden yapılır. Arşiv güncel
canlı sunucunun bütün davranışını kanıtlamaz; kaynakta olmayan karşılaştırmalar
Nihor hakkında kesin iddia olarak kullanılmaz.

PR #10'daki `docs/design/emblem/SYSTEM_V2.md` ve 24 mühürlük katalog temeli
korunur: Kızıl Tempo, Rüzgâr Çemberi, Sismik Yankı, Diken Nöbeti. Henüz combat,
equip ve persistence bağlı değildir. Bu belge o çalışmayı yeniden yapmaz;
gerçek davranış ve kabul sözleşmesini ekler. Uygulama kendi faz PR'ında yapılır.

## Ayrışmanın ölçülebilir karşılığı

| Alan | Arşivdeki referans | M2DEV hedefi | Kabul kanıtı |
|---|---|---|---|
| Beceri dönüşümü | Dread Reaper: normal vuruş sayısı ve olasılıkla Three-Way Cut tetikleme | Kızıl Tempo: başarılı saldırılarla yük kur, beceriyi kullanarak kontrollü tüket | Başarısız/bağışık hedef yük vermez; aynı saldırı iki yük üretmez; kullanıcı tüketimi kontrol eder |
| Alan build'i | Cyclone/Flicker gibi davranış aileleri | Rüzgâr Çemberi: alan baskısının SP ve ısı bedeli; sınırsız açık bırakma yok | SP yoksa hasar yok; ısı tavanı ve yeniden etkinleşme aralığı sunucuda |
| Rün edinme | Beceriye rastgele pasif | Sunucunun kalıcı iki teklifinden seçim; yeniden girişle teklif yenilenmez | Aynı operation ID aynı teklif/sonuç; maliyet tek kez; geçersiz teklif reddi |
| Build geliştirme | Rastgele roll referansı | Hedef satır inceltme, açık maliyet/aralık, savaş dışında aday karşılaştırması | Yalnız seçili satır değişir; sunucu sonucu gelmeden UI başarı göstermez |
| İçerik | Portal/zindan merdiveni | Build rolleriyle çözülebilen görünür boss kuralları; yalnız HP büyütme değil | İşaret→uyarı→etki sırası; tek hedef/alan/dayanıklılık rollerinin farklı ölçümleri |

Bu tabloda yazan avantajlar tasarım hedefidir. Test ve oyuncu geri bildirimi
olmadan “daha iyi” veya “her build dengeli” sonucu çıkarılmaz.

## İlk dört ekol: davranış ile bedel birlikte

- **Kızıl Tempo:** gerçek, geçerli normal vuruşlar sınırlı Tempo oluşturur.
  Üç Yönlü Kesme bu kaynağı tüketip tek hedef bitirişine dönüşür. Bekleme süresi
  aşılınca Tempo biter. Çekirdek yokken bu mekanik çalışmaz. Yük eşiği, süre ve
  çarpan config'tedir; istemcinin vuruş/saati esas alınmaz.
- **Rüzgâr Çemberi:** hareketli alan kontrolü SP tüketir ve ısı biriktirir.
  Isı tavanında durur; kapalıyken kontrollü soğur. Boss/metin yerinden çekilmez;
  yalnız çekilmeye izin verilen normal mob etkilenir. Daha fazla hedef, sınırsız
  toplam hasar veya sınırsız hedef taraması anlamına gelmez.
- **Sismik Yankı:** gecikmeli artçı darbe önce işaretlenmiş zeminde gerçekleşir;
  hedefi sonsuza kadar takip etmez. Oyuncu ayrılır, ölür, harita/instance değişir
  veya çekirdek sökülürse bekleyen işler iptal edilir. VID tekrar kullanımı başka
  bir yaratığı eski event'in hedefi yapmaz.
- **Diken Nöbeti:** gerçek bir PvE darbesini karşılamak sınırlı karşılık yükü verir;
  oyuncu bu yükü beceriyle harcar. Öz hasar, oyuncu hasarı, dot tick'i ve karşılık
  hasarı yeni yük üretmez. Karşılık başka karşılığı tetiklemez. Bu ekol yalnız
  hasar yemek için AFK bırakmaya dönüşmez: süre, hedef ve kullanım sınırı vardır.

Altı sınıf slotunda en fazla bir aktif çekirdek; diğer ekolün destekleriyle 3+3
karışım geçerlidir. Altılı rezonans üçlünün üst profilidir, iki bağımsız çarpan
gibi toplanmaz. Çekirdek ve legacy Arts aynı vuruşa iki kez bonus uygulamaz.

## Rünler: güç ve ödünleşim

Güç/Ritim/Alan/Odak aileleri dört zorunlu yuva değildir; dört açık slotun mevcut
kuralı korunur. Her pasif tanımında fayda, varsa bedel, uyumlu beceri ve üst sınır
aynı config satırından server/client'a gider. Yeni güçlü varyantlar düz pozitif
bonus yığını yerine seçim sunar: geniş alan karşılığında tek hedef etkinliği,
ek şarj karşılığında şarj yenilenme süresi, kısa cooldown karşılığında kaynak
maliyeti. Nihai sayılar FAZ 6 simülasyon ve combat ölçümünde belirlenir.

İki teklif üretmek istemcinin rastgele seçim yapması değildir: teklif kimliği,
havuz/config sürümü, iki aday ve maliyet sonucu DB'de atomik saklanır. Yeni login,
timeout veya tekrarlanan paket ücretsiz yeni aday vermez. “İptal” ve süre dolumu
sonuçları sözleşmede tanımlanmadan tüketim açılmaz. Migration kendi fazında mevcut
bağımlılık sırasıyla hazırlanır; bu belge yeni migration oluşturmaz.

## Boss, portal ve modern UI

İlk boss prototipi üç ayrı kural gösterir: önceden işaretli alan saldırısı,
sınırlı süreli yardımcı yaratık dalgası, tek hedef açık pencere. Parti farklı
build rollerinden faydalanabilir; herhangi bir sınıf/ekol giriş için zorunlu
olmaz. Normal saldırılarla geçilebilir, doğru mekanik uygulaması ölçülen avantaj
sağlar. Ödül aynı sunucu instance sonucundan bir kez verilir.

UI oyuncuya yalnız hasar sayısı değil seçim nedenini gösterir: Tempo/ısı ve
kalan süre, SP maliyeti, çekirdek kimliği, rezonans, uyumsuzluk nedeni, gerçek
boss işareti. Renk yanında simge/metin kullanılır. Efekt yoğunluğu azaltılabilir;
grafik ayarı boss uyarısını veya sunucu doğrulamasını kaldırmaz. Simülatör sonucu
“tahmin”, gerçek test sonucu “ölçüm” olarak ayrı görünür.

## Uygulama ve elle test sırası

1. **FAZ 1:** mevcut Arts süre/şarj ve sayısal sınırlarını düzelt; typed HUD ve
   switchbot/ekonomi güvenliğini kendi görevlerinde tamamla. Yeni mühür gücü açma.
2. **FAZ 3–4:** kalıcı progression, item/attr ve maliyet altyapısı.
3. **FAZ 5:** 24 Savaşçı mühür temeli → gerçek equip/CG-GC → tek Kızıl Tempo
   combat dilimi → diğer üç ekol. Tek dilimin oyun testi geçmeden 96 etkiyi açma.
4. **FAZ 7 sonra 6:** pet bağımlılığı ve rün şeması; kalıcı iki teklif ve bedeller.
5. **FAZ 8–9:** instance/boss kuralları, tek ödül, anlaşılır uyarılar.

Her ekolde aynı gear ve süreyle tek hedef boss, metin ve mob grubu ölçülür:
başarı süresi, hasar, kaynak tüketimi, ölüm, server tick maliyeti. En yüksek
uçlar için config sınırı ve int32/64 ara hesap testleri gerekir. İki oyuncunun
sayaçları birbirini etkilemez. Ölüm, relog, çekirdek sökme, kanal/instance geçişi,
tekrar paket, dolu envanter ve kayıp DB cevabı elle denenir. Sonuçlar ilgili
faz PR'ına yazılır; uygulanmamış tasarım kabul edilmiş sayılmaz.
