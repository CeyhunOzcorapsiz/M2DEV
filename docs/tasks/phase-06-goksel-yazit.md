# FAZ 6 — Göksel Yazıtlar

12 Ekim 2026: [Issue #21 K9–K19](../design/OVERHAUL_DECISIONS.md) eski çelişen mekanikleri iptal eder; bu belgedeki eski aura/ruh/rün/ekol tanımları tarihsel referanstır. Güncel zindan süreleri K17, kişisel VFX son K19 yorumudur.
Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 5, 7. Master plan kapsamı: §5. Migration numarası K1 gereği PR açılırken belirlenir.
Branch: `codex/phase-6-goksel-yazit`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 6-VERİ Rün kataloğu ve kayıt

8 Ekim ek sözleşme: [özgün PvE](../DESIGN_DIFFERENTIATION.md).

- [ ] İki seçenekli teklif kimliği/adayları/config sürümü ve maliyeti atomik
  saklanır; relog/timeout/tekrar paket ücretsiz teklif veya ikinci sonuç üretmez.
- [ ] Güçlü varyantların bedeli/tavanı tooltip ve server'da eşleşir; alan/tek
  hedef, şarj/yenilenme, cooldown/kaynak ödünleşimleri gerçek combat'ta ölçülür.

**İş:** §5'teki rün/pasif kataloğunu Türkçe config ile uygula; player_skill_rune migration (PR açılırken sıradaki boş numara) ve CG/GC pencere ekle. Beceri başına dört yuva mitik node'larla açılır; aynı pasif aynı beceride bir kez olabilir. Yazıt Kalemi silme, Mastery ve Focus kurallarını kur; kayıt GD/DG ile ayrı yüklenir.

7 Ekim özgünleştirme yönü: [SYSTEM_V2](../design/emblem/SYSTEM_V2.md).
Güç/Ritim/Alan/Odak filtreleri zorunlu yuva türü değildir. Sunucu iki geçerli pasif
seçeneği sunar; maliyet/bekleyen teklif kalıcı ve atomiktir, relog teklifleri
yeniden atmaz. Bu FAZ 6 işi henüz uygulanmadı; FAZ 5 temel PR'ı rün kodu içermez.

**Kabul kriterleri:**

- [ ] Rün açma/takma/silme durumları kalıcıdır; maliyet, dört yuva tavanı ve eşik sunucudadır; önce bağımlı şemanın uygulanabilirliği doğrulanır.
- [ ] Teklif oluşturma/seçme/silme tekrarlarında tek sonuç; relog/restart sonrası
      aynı teklif, süresi geçmiş veya başkasına ait teklif reddi; iki seçeneğin
      aile/beceri/benzersizlik kuralları ve numarası PR açılırken belirlenen migration kayıt sözleşmesi.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Rün aç/yükselt/tak, relog/restart/kanal değiştir; olmayan rün, yetersiz materyal ve kısa paket dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 6-ETKİ Beceri kombinasyonları

**İş:** Rün hook'larını mühür/beceri motoruna bağla; aynı bonusun iki kez uygulanmasını ve sınıf dışı kombinasyonları engelle.

**Kabul kriterleri:**

- [ ] Tüm aktif/pasif etkiler config ile izlenir; limitler ve cooldown uygulanır; flag kapalı derlemede paket/UI görünmez.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Mühür+rün kombinasyonlarında beklenen stat/hasarı ölç; tak/sök, reset, cooldown spam ve sınıf dışı seçimi dene; efektif skill level 50 ve dördüncü/beşinci yuva sınırını test et.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **BUILD-05 kalıcı iki teklif**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
