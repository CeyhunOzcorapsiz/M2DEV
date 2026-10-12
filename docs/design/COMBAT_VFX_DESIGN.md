# K19 — Kişiselleştirilmiş isabet efektleri

Kaynak: [son K19 yorumu](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/21#issuecomment-6123126106).
Bu yorum önceki K19'u genişletir ve onun yerini alır. Tasarım kaydıdır;
oyun içinde yeni efekt üretilmedi. [vfx_profile.txt](vfx_profile.txt) JSON biçimli
taslak veri tablosudur (`design_only`, `runtime_enabled: false`), mevcut loader'ın
girdi dosyası değildir. Üretim formatı/asset eşlemesi grafik PR'ında kesinleşir.

## Dört katman

| Katman | Seçici | Görünen kimlik |
|---|---|---|
| Temel | 8 alt sınıftan biri | Parlama + kıvılcım; ağır toz, delici ışık, duman/kor veya statik çıtırtı |
| İmza | 16 ekolden biri | Renk ve şekil; kesik, bumerang, çatlak, çelik pul, siluet, reaktif damla vb. |
| Damga | Beceriye seçilen en fazla 3 Hüner Damgası | Güç iri kıvılcım; Ritim afterimage; Alan halka/ikinci patlama; Odak kaynak boyutu |
| Durum | Kritik / zirve / tutulan Yemin | Halka dalga ve pop / büyük patlama / ayakta ince Yemin ışığı |

Tablo 8 temel profil, 16 imza ve 4 aile değiştiricisi tanımlar; kodda sabit
efekt adı olmaz. Kesin hex paletleri ve issue'da örneklenmeyen alt sınıf detayları
**görsel review bekleyen öneridir**. Gölge Eş hareket izi görseldir; çekirdek
ışınlanma mekaniği değildir. Toksin Simyası reaktifleri sarı/beyaz/gümüş; tepkime rengi ayrıdır.

## Zamanlama, ayarlar ve okunabilirlik

- Çekirdek additive parlama 80–120 ms; 6–14 yerçekimli kıvılcım 250–400 ms;
  kritik ek halka dalgası. Üç damga birleştirilince bile isabet başı **14** tavanı aşılmaz.
- Kritik/zirvede yalnız kendi karakterinin görsel animasyonu 40–60 ms duraksar.
  Hit-stop kapatılabilir; hafif kamera sarsıntısı kapatılır/şiddeti ayarlanır.
  Sunucu tick'i, oyuncu hareket/cast doğrulaması ve input işleme dondurulmaz.
- K16 kısa/tam sayılar; ekol rengi, kritik pop. Aynı hedefe 100 ms içindeki
  sayılar birleştirilir. Boyut, yalnız kritik, gizle ve tam sayı ayarları.
- Öncelik: **boss telegraph > kendi > parti > diğer oyuncu**. Telegraph daima
  üst katman, kapatma veya bütçe kesintisi yok. Diğerleri Tam/Sade/Kapalı;
  kalabalıkta sadece Temel katman kalır. Kritik/Yemin vurgusu telegraph'ı örtmez.
- Ekran toplam parçacık tavanı henüz verilmedi; ölçülerek seçilecek ve runtime
  etkinleştirmeden önce zorunlu olacak. Tablodaki null, sınırsız bütçe izni değildir.

## Ücretsiz kozmetik stiller

Ekol başına Varsayılan, Başarım ve Sezon/Arşiv olmak üzere üç stil. Hesap
geneli koleksiyon ve önizleme; sadece renk/parçacık dokusu değişir.
Şekil/boyut/zamanlama/hasar değişmez. K19'un mağaza sözü planın ücretli
hiçbir şey yok kararını kaldırmaz; ücretli satış/asset/servis eklenmez.

## Uygulama sınırı ve bağımlılıklar

- `ENABLE_COMBAT_VFX` arkasında istemci uygulaması. İsabet/kritik mevcut hasar
  paketinden; yeni hasar paketi yok. Yerel ekol/damga kendi durumundan.
- Başka oyuncunun ekol/damga metadata bilgisi motor PR'ındaki tipli
  `GC::EMBLEM_STATE` yayınına bağlıdır. Bu veri PR'ı o paketi değiştirmez;
  motor PR'ı genişlik/boyut/sürüm/iki uç static_assert uyumunu doğrular.
- İlk bağımsız dilim: isabet, sayı birleştirme, bütçe. İkinci: ekol imzası ve
  damga katmanları motor/damga paketleriyle. Temizlik-2'ye kod değişikliği karıştırılmaz.
- Mevcut `.mse`/`.mde`/parçacık/doku yeniden renklenir/zamanlanır;
  GFX-05 kaynak/lisans tablosu olmadan asset kullanılmaz. Rakip dosyası alınmaz.

## Kabul ve elle test — henüz çalıştırılmadı

- [ ] 8 alt sınıf × 2 ekol yan yana video/görüntü; 4 aile ve üç damga birleşimi.
- [ ] Üç stilde şekil/boyut/zaman eşit; statlar değişmez; önizleme/arşiv hesap geneli.
- [ ] Kalabalık/boss ve düşük/yüksek profil; telegraph her ayarda/bütçe basıncında görünür.
- [ ] Aynı sahne/donanımda FPS/frametime/bellek önce-sonra tablosu.
      1.000 oyunculu merkezde 60 FPS hedeftir; ölçülmedi.
- [ ] Hit-stop/kamera kapalı ve açık; input ve server tick etkilenmez, gecikme/tekrar paket güvenli.
- [ ] 100 ms sayı sınırı, kritik/ekol ayrımı ve tam sayı/boyut/gizleme ayarları.
- [ ] Ekran ve isabet parçacık tavanları; diğer oyuncu Tam/Sade/Kapalı, device reset/warp, flag açık/kapalı.
