# FAZ 4 — Dokuz efsun ve zanaat

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 1. Master plan kapsamı: §11, §13; migration 008.
Branch: `codex/phase-4-efsun-ve-kure`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 4-SLOT Dokuz efsun uçtan uca

**İş:** ITEM_ATTRIBUTE_MAX_NUM=9; item/DB/TPlayerItem/paket/client/offline shop ve ticaret boyutlarını beraber güncelle; migration 008 ekle.

**Kabul kriterleri:**

- [ ] Eski 7 efsun kayıpsız taşınır; tüm taşıma/kaydetme yollarında 9 slot korunur; client/server flag uyumludur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] 9 farklı efsunlu item'i ticaret, pazar, depo, relog ve restart üzerinden dolaştır; eski item ve yanlış boyutlu paket dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 4-KÜRE Zanaat havuzu ve tier

**İş:** Annulment/Exalted/Chaos/Divine ve Greater, 8. slot araçları, 9. Kadim Sözler ve Kilit Küresi kurallarını ortak TryChangeAttribute ile uygula.

**Kabul kriterleri:**

- [ ] 1–5/6–7/8/9 havuzları ayrıdır; Kilit yalnız seçilen satırı korur; sarf bir kez tüketilir; T5/T10/İlahi tier kalıcıdır.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her küreyi izinli/yasak slotta dene; kilitli Chaos ve tekrarlı paket dene; tüketim ile item değişiminin atomikliğini doğrula.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 4-GEM Ruh taşları

**İş:** Yeşil/Mavi Gem limitlerini ve Dragon Soul altyapısıyla Ruh Taşları +12/Egzotik envanterini uygula.

**Kabul kriterleri:**

- [ ] Gem değerleri plan tavanını aşmaz; taş sök/tak %100 başarılıdır; ayrı pencerede slot/sahiplik doğrulanır; mevcut DS verisi için dönüşüm belgelenir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Alt/üst roll ve tekrar kullanım dene; taş sök/tak, dolu envanter, relog ve kanallar arası geçişte bonusları ölç.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **ITEM-02 ve CRAFT-04**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
