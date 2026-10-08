# FAZ 11 — Sefer ve Sigiller

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 9. Master plan kapsamı: §19–20; plan rezervasyonu 012.
Branch: `codex/phase-11-sefer-sigil`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 11-SEFER Çevrimdışı zamanlayıcı

**İş:** Settler/mission verisi, perkler ve 1/3/6/12/24 saat kolay/zor seferlerini uygula; sonuç start_time+duration üzerinden login/pencere açılışında hesaplanır; GC::EXPEDITION kullan.

**Kabul kriterleri:**

- [ ] %60 sonraki süre kapısı ve Ustalık slotu işler; sistem clock/overflow sınırları kontrollüdür; tek ödül claim olur; önce Faz 8'de belirlenen migration numarasına uyulur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Oyuncu offline iken bitir; login ve pencere açılışını yarıştır; iki claim, restart, yanlış settler/süre ve zaman sınırlarını dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 11-SIGIL Endgame ekipmanı

**İş:** Sigil seviye/tier/değiştirme ve Takım Seferi/uç zindan drop havuzunu uygula; Rare+ yerleşimciler için özgün tasarımı config'e ekle.

**Kabul kriterleri:**

- [ ] Bonus havuzu ve tier tavanları kontrollüdür; upgrade/reroll maliyeti tek kez tüketilir; flag, item tipi ve kalıcılık uyumludur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Sigil upgrade/reroll, başarısız ödeme, dolu envanter, relog/kanal/restart ve antiflag testlerini yap.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **COMPANION-07 sefer sözleşmesi**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
