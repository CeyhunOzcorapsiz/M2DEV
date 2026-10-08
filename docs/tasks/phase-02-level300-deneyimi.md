# FAZ 2 — 1–300 deneyimi

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 1. Master plan kapsamı: §1, §21–22.
Branch: `codex/phase-2-level300-deneyimi`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 2-EXP İlerleme eğrisi

**İş:** tools/exp_curve.py ile 1–300 EXP eğrisini 60–90 dakika hedefi için kalibre et; varsayımları ve ölçüm senaryosunu kaydet.

**Kabul kriterleri:**

- [ ] Tablo monoton ve taşmasızdır; kontrollü rota ölçümü 60–90 dakikadır; 300 sonrası EXP davranışı Paragon'a uyumludur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Yeni karakteri tam rotada oynat; 254/255/256/299/300 sınırlarını ve EXP yüzdesini ölç; ölüm ve relog sonrasını dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 2-ROTA Haritalar ve moblar

**İş:** 2. köy, Örümcek 1–2, Sürgün 1–2, Eskişehir, Nefrit, Gautama, Yıldırım rotasını spawn/proto/drop ile tamamla.

**Kabul kriterleri:**

- [ ] 1–30/30–50/50–75/75–100/100–120/120–150/150–200/200–250/250–300 aralıkları işler; 300 öncesi gear geliştirme sunucuda engellenir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her haritaya giriş/çıkış, spawn, drop ve seviye kapısını dene; 299'da refine isteğini paketle gönder; 300'de doğru davranışı doğrula.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 2-BAŞLANGIÇ Sandık, yüzük ve pity NPC

**İş:** Lv1 sandığı +9 set, 200+200 efsun sarfı, EXP/Vio, Perma Adder ve Yoldaş Okuması içerir; Balıkçı/Genel Satıcı fiyatlarını kur; ışınlanma yüzüğünü entegre et.

**Kabul kriterleri:**

- [ ] Başlangıç ödülü bir kez verilir; dolu envanterde kayıp/dupe yoktur; NPC fiyatları planla eşleşir. F5 switchbot ile çakışması çözülüp tuş planı belgelenir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Sandığı tekrar aç; dolu envanter ve relog dene; 1.000 yang gear ve 2,5 milyon switcher al; her ışınlanma kapısını ve tuşu dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **ROUTE-02 ve JOURNEY-09**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
