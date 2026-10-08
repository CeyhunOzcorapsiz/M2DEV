# FAZ 12 — Wiki, simülasyon ve denge

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 1–11. Master plan kapsamı: §21–22; doğrulama.
Branch: `codex/phase-12-denge-wiki`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 12-WIKI Veri üretimi ve simülatör

**İş:** tools/gen_wiki_data.py ile proto/config'ten drop, giriş, refine, mühür/rün ve simülatör verileri üret; hedef ağı, aranabilir sistem gezinmesi, kozmetik kaynak/önizleme ve ayar entegrasyonunu tamamla; sabit simge sayısını tasarım kısıtı yapma.

**Kabul kriterleri:**

- [ ] Wiki ve UI canlı server config/CRC ile eşleşir; fazlası el ile kopyalanmış stale veri yoktur; PvE sıralaması ve tıklama yolları çalışır.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her butonu ve kısayolu dene; wiki değerini gerçek drop/refine/giriş ile kıyasla; bozuk/eksik config ve dil değişimini dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 12-EKONOMİ Kazanç bandı

**İş:** tools/economy_sim.py ile saatlik yang/drop, Yang Faktörü/Çift Yang/Drop Şansı ve pity fiyatlarını hedef banda kalibre et.

**Kabul kriterleri:**

- [ ] Portal/farm/seviye yang kaynakları ve yüksek zindanların yang düşürmemesi doğrulanır; drop sandık/portal dışı kuralına uyar; band varsayımları raporludur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Bir saatlik kontrollü farm/portal/zindan ölç; simülasyonla karşılaştır; yüksek statlarda çarpım/tavan ve RNG örneklem sonuçlarını incele.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 12-DENGE 16 ekol ve regresyon

**İş:** tools/emblem_sim.py ile DPS/temizleme puanlarını raporla; 1–300, P0–1000 ve endgame bütün akışı test et; performans ve syserr turu yap.

**Kabul kriterleri:**

- [ ] Her ekol oynanabilir hedef bandına girer; tam migration zinciri ve temiz build geçer; oyuncu sayısı arttığında pulse/SQL bütçesi ölçülür; açık kritik review bulgusu yoktur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] 16 ekolde boss/metin/kalabalık parkurunu oyna; uzun seans ve concurrent oyuncu testi yap; shop/item/quest/relog/kanal regresyonunu tekrar dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **STYLE-12, OBSERVE-12 ve hedef ağı**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
