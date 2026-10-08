# FAZ 10 — Tılsım ve gear merdiveni

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 4. Master plan kapsamı: §12, §14–16, §20.
Branch: `codex/phase-10-gear-merdiveni`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 10-TILSIM Altı element ve çekirdek

**İş:** ITEM_TALISMAN, 7 slot, +200/SR maliyeti ve 6 tılsım şartıyla çekirdeği uygula; mob elementi ve HP bar ikonunu tamamla.

**Kabul kriterleri:**

- [ ] +200'de plan bonusları ve 20.100 Ruh Taşı temel maliyeti doğrulanır; her 50'de SR sıçraması vardır; element portalda da çalışır.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] +49/50/99/100/199/200 sınırlarını test et; eksik tılsımla çekirdek tak; mob ikonu/element hasarı ve relog karşılaştır.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 10-BECERİ Güçlendirici ve yüzük

**İş:** ITEM_SKILL_BOOSTER M1–M5/G1–G7/P ve Kutsama Yüzüğü %10–100/Egzotik ile Demirci Becerisi bonuslarını uygula.

**Kabul kriterleri:**

- [ ] Beceri-vnum eşleşmesi ve sınıf şartı sunucudadır; ComputeSkill hasar/cooldown tavanları işler; bonuslar tekrar uygulanmaz.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her kademe yükseltmesini ve başarısız materyal akışını dene; farklı beceri/sınıf item'i tak; cooldown ve statları ölç.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 10-GEAR Tier ve kalıcı sarflar

**İş:** §15 gear merdivenini Celestial itemleriyle tamamla; yeni vnum 90000–99999 aralığında çakışmasızdır; §16 kalıcı çiy/iksir affect'lerini uygula.

**Kabul kriterleri:**

- [ ] Proto, model, ikon ve drop/refine kaynakları tutarlıdır; kalıcı affect stacking kuralları ve item tüketimi atomiktir; roll/Gem tavanları korunur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her tier'ı elde et/refine et; item link/ikon/model kontrol et; kalıcı sarfı tekrar kullan, relog/ölüm/kanal değişimi sonrası bonusu ölç.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)

