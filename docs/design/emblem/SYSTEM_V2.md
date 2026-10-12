# Kadim Mühürler ve Göksel Yazıtlar — özgün sistem yönü

12 Ekim 2026: [Issue #21 K9–K19](../OVERHAUL_DECISIONS.md) eski çelişen mekanikleri iptal eder; bu belgedeki eski aura/ruh/rün/ekol tanımları tarihsel referanstır. Güncel zindan süreleri K17, kişisel VFX son K19 yorumudur.
Güncel kararlar: [OVERHAUL_DECISIONS](../OVERHAUL_DECISIONS.md) K1–K19,
özellikle K7 ve tasarım amaçlı `catalog-v2.json`, aşağıdaki 7 Ekim prototip
notlarının yerini alır. PR #10 yalnız v1 kural temelini taşır; nihai rezonans
bonuslarını veya canlı motoru etkinleştirmez.

7 Ekim 2026 kullanıcı talebi: mevcut aileyi koruyarak daha farklı ve modern bir
sistem geliştir. PvE kapsamı, 96 mühür/16 ekol, 6 sınıf slotu, 3/6 rezonans,
4 beceri yazıt yuvası ve master faz bağımlılıkları korunur.

## Oyuncunun seçimi

Sınıfı güçlendiren sıradan yüzde yığınları yerine oyuncu önce **oynanış biçimini**
seçer. Alt sınıf başına iki ekol: her ekolde bir davranış dönüştüren çekirdek ve
beş destek. Altı sınıf slotunda en fazla **bir aktif çekirdek** bulunabilir.
Aynı mühür iki kez takılamaz. Destekler ekol kimliğini güçlendirir; tek bir zorunlu
ham hasar seçimine dönüşmemesi için kaynak, alan, ritim ve savunma rolleri ayrıdır.

3+3 karışık build geçerlidir: bir ekolün çekirdeğiyle diğer ekolün desteklerini
birleştirir. İki ekolün üçlü eşikleri ayrı hesaplanır. Altılı rezonans aynı ekolün
üçlü bonusuyla bağımsız çarpan gibi üst üste eklenmez; altılı profil üçlünün üst
sürümüdür. `resonance3` bitleri erişilen eşikleri bildirir, doğrudan bonus toplamı
değildir. Nihai stat ve DPS katsayıları simülasyon/savaş testinden önce sabitlenmez.

## İlk dört ekol

| Alt sınıf | Ekol | Oynanış yönü | Sınır / bedel |
|---|---|---|---|
| Bedensel | Kızıl Tempo | Ritimli tek hedef serisi; doğru vuruş sırası | Ritim bozulduğunda seri yeniden kurulur |
| Bedensel | Rüzgâr Çemberi | Hareketli alan baskısı ve toplama | Tek hedef patlaması Kızıl Tempo'nun rolünü almaz |
| Zihinsel | Sismik Yankı | Zamanlı artçı darbeler ve beceri sırası | Zincir/tick/menzil tavanları, gecikmeli hasar |
| Zihinsel | Diken Nöbeti | PvE darbelerinden sınırlı karşılık yükü | Süre/stack/hedef tavanı, öz hasar veya oyuncu vurma ile yük yok |

Her ekolün Odak/Akış/Ufuk/İvme/Siper destekleri var. Katalogdaki açıklamalar
tasarım niyetidir; henüz hasar formülü veya tamamlanmış combat handler değildir.
Eski Alternative Arts hook'ları geçiş sırasında iki kez bonus uygulamayacak.

## Geliştirme deneyimi

- Roll İnceltme ekranında hedef satır seçilir, diğer satırlar kilitli gösterilir.
  Maliyet ve mümkün aralık işlemden önce görünür. Sunucu yalnız seçilen satırı
  değiştirir; artan deneme maliyeti ve DB atomikliği korunur.
- +0→+5 kopya besleme ekranı önce/sonra tavanını gösterir; seviye başına %5 artış.
  Kaynak item sunucu tarafından kilitlenip atomik tüketilmeden gelişim verilmez.
- Build önizlemesi mevcut ve aday altılı düzeni yan yana gösterir: çekirdek,
  etkin rezonanslar, kilit ve sınıf uyumsuzluğu. Önizleme item tüketmez veya stat
  uygulamaz. Kayıtlı build değişimi savaşta/cooldown'da sunucuda reddedilir.
- Shift ayrıntısı formülü, ölçekleme kaynağını ve tavanını açıklar. Ölçülmemiş
  DPS sayısı UI'da kesin sonuç olarak gösterilmez.

## Rün yönü — FAZ 6, bu PR'da uygulanmaz

Dört yuva Yıldız Haritası mitik düğümleriyle açılır; aynı pasif aynı beceride
yalnız bir kez bulunabilir. Pasifler dört okunabilir aileye ayrılır: **Güç**,
**Ritim**, **Alan**, **Odak**. Aileler zorunlu birer yuva değildir; oyuncunun
seçenekleri korunur. Focus ekol mekaniğini değiştirir; Mastery'nin efektif beceri
seviyesi 50 tavanıyla ve diğer seviye bonuslarıyla bir kez hesaplanması gerekir.

Özgün ek: yazıt üretiminde sunucu geçerli havuzdan iki seçenek sunar; oyuncu
birini seçer. Bu seçim relog ile yeniden atılamaz: maliyet ve bekleyen teklif DB'de
atomik oluşturulur, tüketim/sonuç tek kez işlenir. Yazıt Kalemi pasif silme akışını
korur. Bu mekanik FAZ 6 teklif kaydı/CG-GC/GD-DG sözleşmesinde ayrıntılandırılacak;
010 migration burada yazılmaz. İşlem tekrarları ve teklif zaman aşımı ayrı testtir.

## Modern atölye UI sözleşmesi

**Mühür Atölyesi:** üstte alt sınıf ve iki ekol filtresi; solda gerçek item
kataloğu/arama, ortada altı slot, sağda çekirdek/rezonans ve aday karşılaştırması.
Alt panelde Tak/Sök, İncelt, Besle işlemleri; her işlem maliyet ve sonucu açıklar.
Aura/ruh/yoldaş ayrı sekmedir; toplam 15 slot ve aura için iki Mistik sınırı korunur.

**Yazıt Masası:** beceri seçimi, kilitli/açık dört yuva, pasif aile filtresi,
bekleyen iki seçenek ve açık silme/maliyet özeti. Bekleyen işlemde tekrar gönderim
engellenir. Sunucu cevabı gelmeden item veya bonus başarı durumu gösterilmez.

Ortak modern palette/font/buton durumları kullanılır. Bilgi yalnız renk değildir:
çekirdek/destek etiketi, 3/6 sayaç, kilit nedeni ve boş slot açıklaması vardır.
CG/GC v2 cevabı yokken yeni canlı atölye açılmaz; eski GM komutları yeni sistemin
üretim backend'i yapılmaz. Bu belge ekran tasarımıdır; yeni oyun UI'ı henüz yoktur.

## İlk uygulama: veri ve kural çekirdeği

- Kaynak: `catalog-v1.json`; 24 prototip kimliği 51001–51024. Bunlar **item vnum
  değildir**; gerçek item dağılımı/proto çakışma kontrolü sonra yapılır.
- `tools/emblem/compile_catalog.py`: şema/rol/sınıf/ekol/kimlik denetimi;
  canonical UTF-8 JSON'un aynı server/client kopyası ve CRC'li native metadata.
- `emblem_build_rules.h`: `ENABLE_EMBLEM_V2` arkasında altılı build doğrulaması.
  Geçersiz sonuç kısmi rezonans/çekirdek verisi taşımaz; bozuk katalog reload'u
  önceki geçerli veriyle çalışmaya devam eder. Bu validation bir equip transaction
  değildir; sahiplik/envanter/antiflag/DB satır kontrolü sonraki integration işidir.
- Flag üretim service/Locale dosyalarında açılmadı. Config boot loader, runtime CRC
  karşılaştırması, item/equip kaydı, combat hook ve CG/GC henüz bağlı değildir.

FAZ 3–4 tamamlanmadan canlı entegrasyon/güç verilmez. Veri ve bağımsız kural
çekirdeği önden hazırlanır; FAZ 5 tamamlandı sayılmaz. Review kullanıcı isteğiyle
bekler. Yeni PvP etkisi veya SQL migration eklenmez.
