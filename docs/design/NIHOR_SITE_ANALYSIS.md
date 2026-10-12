# Nihor site karşılaştırması — Issue #21

12 Ekim 2026. Kaynak: [Issue #21 ve yorumları](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/21),
[Nihor topluluk veritabanı](https://nihor2.com/database).
Bu belge site metnini, görsellerini veya efekt dosyalarını kopyalamaz.

## Kanıt ve kapsam

Codex canlı tarayıcıda genel item kataloğunun **2.477** kayıt durumunu,
[amblem kataloğunda](https://nihor2.com/database?catalog=emblem) **187** toplamı,
[sınıf filtresinde](https://nihor2.com/database?catalog=emblem&type=class_emblem) **96**,
[aura filtresinde](https://nihor2.com/database?catalog=emblem&type=aura_emblem) **24** kaydı gördü.
Aura ve sınıf tablolarında aşağıdaki etki örnekleri doğrudan okundu. Bu,
bütün kayıtların tek tek denetlendiği veya video/FPS ölçümü yapıldığı anlamına gelmez.
40 pasif / 24 ruh / 3 binek dağılımı, 141 kehanet ve 16 video incelemesi
Claude'un issue raporudur; bu tur bağımsız sayım/video analizi yapılmadı.
Canlı sitedeki aralıklar issue'nun bazı örnekleriyle birebir aynı değildir;
karşılaştırmada isim çevirisi ve davranış döngüsü de dikkate alınır.

## İptal edilen benzerlikler ve yeni tasarım

| Eski M2DEV yönü | Kaynakta gözlenen / Claude tarafından bildirilen benzerlik | Aktif karar |
|---|---|---|
| 24 aura, Normal/Mistik stat havuzları | Mana Illusion, Strong Shield, Ghostwalk, Iron Skin gibi satırlar stat/bedel havuzudur; eski K5 yapısal olarak benzer | K5 iptal → K9 davranış koşullu, sabit Yeminler; 3 yuva, en fazla 1 Ağır |
| 24 ruh statı ve nadirlik yükseltme | Spirit yapısı benzerliği Claude raporu | K10 boss ilk kesim / üst zorluk Hatırası; hesap koleksiyonu, 4 yuva |
| Pet stat/ekipman/EXP çarpanları | Mount üçlü çarpan benzerliği Claude raporu | K11 aktif rol yeteneği, tek yuva; stat ve EXP çarpanı yok |
| Rastgele beceri pasifi | Sınıf tablosunda görünen Celestial Rune kayıtları rastgele pasif ve tekillik tarif ediyor | K12 üç kademede iki deterministik seçenekten biri; Hüner Damgaları |
| Normal vuruştan Tempo / Üç Yönlü döngüsü | Dread Reaper ve Raging Fury normal vuruş/yük/Üç Yönlü ilişkisi | K13-0 server tick ile oyuncu zamanlaması; 250 ms pencere |
| Aç/kapa Kılıç Çevirme, tick ve çekme | Cyclone Art/Rush ve Attracting Cyclone aynı genel döngüyü gösteriyor | K13-1 gidiş/dönüş halkası ve konumsal yakalama; toggle/çekme yok |
| Tekrarlanan artçı hasar | Eruption benzerliği Claude raporu | K13-2 Fay Hattı: çizgi/beceri kesişimi, sınırlı hedef başı vuruş |
| Diken adı | Thorns çağrışımı Claude raporu | K13-3 Demir Nöbet; savunma yükü ve kontrollü boşaltma |
| Işınlanma ve zincir | Combo/Flicker kayıtları şarj, sıçrama ve otomatik zincir içeriyor | K13-4 Gölge Eş: yerinde kopya ve açıya bağlı Kıskaç |
| Zehir ölümü/patlama/yayılma | Poison Dart Empowerment ölüm patlaması ve zincir döngüsü gösteriyor | K13-5 sırayla Kükürt/Tuz/Cıva ve seçilen tepkime; ölüm zinciri yok |

Ekol 6–15 korunması Claude mimari kararıdır; her birinin yeni içerikte tekrar
isim/etki/aralık taraması yapılmalıdır. Fırtına Yükü'ne felç alanı eklenmez;
Ejderha Nefesi yanık tavanı 5 kalır. Sadece isim değiştirmek farklılaşma kanıtı değildir.

## K14–K19'un oyuncuya etkisi

- Ekipman tek Isıl İşlem 0–10 ekseninde ilerler. Kırılma/gerileme yok;
  kötü inceltmede eski değer korunur, kaynak bütçesi tüketilir.
- Bölge Direnç Eşiği hasarı kademeli azaltır; sıfır hasar kapısı yok.
  Kısa sayı gösterimi, tam sayı modu, ölçer ve seans özeti aynı dili kullanır.
- Zindan hızı hata değildir: Normal 1–3, Usta 3–5, Efsane 6–10 dk.
  Değer/sınıf dengesi, kısa mekanik ve saatlik ödül bütçesi korunur.
- Otomatik ganimet petsiz de temel özellik; materyal deposu ve Ganimet sohbet özeti.
- Son K19: her build kendi isabet imzasını taşır. Alt sınıf + ekol + damga + durum;
  telegraph her zaman öncelikli, diğer oyuncu efektleri bütçeyle sadeleşir.
  Rakip asset kullanımı veya ölçülmemiş 60 FPS başarı iddiası yoktur.

## Uygulama ve review

Tam sayısal kararlar [K9–K19 kaydında](OVERHAUL_DECISIONS.md), tasarım verisi
[schema 3 katalogda](emblem/catalog-v2.json), kişisel efektler
[VFX tasarımında](COMBAT_VFX_DESIGN.md). Bu PR doküman/veridir; DB/paket/runtime değişmez.
Temizlik-2 ayrı PR'da ilerler. Yeni mekanik için veritabanı isim/etki/aralık araması
ve M2DEV farkı PR'da kaydedilir; gerçek eşleşme engelleyicidir.
