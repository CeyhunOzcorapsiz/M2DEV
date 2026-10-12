# FAZ 5 — Mühür motoru, aura ve ruh

12 Ekim 2026: [Issue #21 K9–K19](../design/OVERHAUL_DECISIONS.md) eski çelişen mekanikleri iptal eder; bu belgedeki eski aura/ruh/rün/ekol tanımları tarihsel referanstır. Güncel zindan süreleri K17, kişisel VFX son K19 yorumudur.
Durum: Veri ve bağımsız build doğrulama çekirdeği başladı; canlı entegrasyon ve review bekliyor.
Bağımlılık: 3, 4. Master plan kapsamı: §4–7.
Branch: `codex/phase-5-muhur-motoru`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

İlk dilim branch'i: `codex/phase-5-muhur-foundation`; UI-06 PR #9 merge edildikten sonra
güncel main üzerine taşınan Ready for review PR #10. FAZ 3–4 bitmeden aktif gameplay/item/CG-GC entegrasyonu yapılmaz.
Özgün yön ve modern atölye sözleşmesi: [SYSTEM_V2](../design/emblem/SYSTEM_V2.md).

## 5-TEMEL Veri ve build kuralları — ilk dilim

- [x] İlk 24 savaşçı mührünün prototip kimliği, Türkçe niyeti ve dört ekolü.
- [x] Aynı canonical server/client JSON, CRC'li generated native metadata;
      derleyici bozuk kimlik/rol/ekol yapısını reddeder. Runtime CRC kontrolü bekler.
- [x] Altı slot, tek çekirdek, sınıf/ekol/benzersizlik ve 3/6 eşikleri;
      3+3 karışık build ve geçersiz reload sonrası eski katalog korunması.
- [x] MSVC Release izole native test, ENABLE_EMBLEM_V2 açık/kapalı: CTest 2/2.
- [ ] Config boot yüklemesi ve gerçek runtime CRC uyuşmazlığı testi.
- [ ] Item sahipliği/antiflag/equip transaction, DB etkilenen satır kontrolü.
- [ ] CG/GC atölye, combat handler, roll/geliştirme/aura/ruh entegrasyonu.
- [ ] Full game/db, Linux CI, migration (gerekirse), açılış/syserr ve canlı UI.

Doğrulama: `python tools/emblem/compile_catalog.py`; yeniden üretim `--write`.
`tools/tests/phase5` native derleme/CTest. Bunlar hasar/DPS veya oynanabilir
sistem kanıtı değildir. Server/client/quest tam derlemesi, DB ve canlı test bu
temel dilimde çalıştırılmadı; mevcut service/Locale flag'i açılmadı.

## 5-MOTOR Veri güdümlü mühürler

**İş:** Alternative Arts temelinden CEmblemManager ve ITEM_EMBLEM motorunu kur; EMBLEM_INVENTORY 6 sınıf+4 aura+4 ruh+1 yoldaş = 15 slot içerir. Türkçe config, tavan/seçim, aktif oyuncu seti ve CG/GC UI uygula; socket/attr kayıt sözleşmesini belgeleyip istemci config CRC üretimini tamamla.

**Kabul kriterleri:**

- [ ] Flag açık/kapalı çalışır; config server/client CRC eşleşir; takma/sökme bonusu tam bir kez uygulanır; geçersiz item/slot reddedilir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Tak/sök/dönüştür döngüsü ve relog yap; bozuk config/CRC, sınıf dışı mühür ve kopyalanmış paketi dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 5-SAVAŞÇI İlk 24 mühür

8 Ekim davranış sözleşmesi: [özgün PvE](../DESIGN_DIFFERENTIATION.md).
PR #10'un 24 mühür/kural temeli korunur. Önce Kızıl Tempo gerçek equip ve combat
dilimi, sonra Rüzgâr Çemberi/Sismik Yankı/Diken Nöbeti uygulanır.

- [ ] Başarılı vuruş kaynak sayacı, oyuncu kontrollü tüketim ve süre sınırı;
  legacy Arts ile çift bonus yok. İki oyuncu/immune/tekrar hit testi yapılır.
- [ ] SP/ısı bedeli, boss çekme istisnası, gecikmeli event iptali ve karşılık
  recursion sınırı server'da; gerçek tek hedef/metin/kalabalık ölçümleri raporlanır.

**İş:** Bedensel ve Zihinsel Savaşçı için ikişer ekolün toplam 24 mühür etkisini, beceri dönüşümlerini, roll inceltmeyi ve 3/6 rezonansını uygula. Aynı mühür kopyasıyla +0→+5 besleme, seviye başına %5 roll tavan artışı, artan inceltme maliyeti ve Shift tooltip formülünü tamamla.

**Kabul kriterleri:**

- [ ] 24 etki test_server loguyla doğrulanır; seçilen roll dışında satır değişmez; rezonans ve DPS tavanları belgelenir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her mühürle beceri kullan; 2/3/5/6 rezonans sınırını ve stat penceresini kontrol et; inceltme/dupe/maliyet testlerini yap.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 5-AURA Ruh ve kalan sınıflar

**İş:** Aura/ruh mekaniklerini config'e ekle: dört aura yuvasında en fazla iki Mistik, dört ruh yuvası ve Elemental Toz yükseltmesi; Efsanevi Saflaştırma %50 toz iadesi. Kalan 72 mühürü sınıf sınıf ve ayrı inceleme commit'leriyle aynı faz PR'ında tamamla; 16 ekol ölçümü hazırla.

**Kabul kriterleri:**

- [ ] Toplam 96 sınıf mührü ve aura/ruh katalogları izlenebilir; sınıflar arası beceri hook'ları sızıntı yapmaz; PvP etkisi eklenmez.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her ekol için boss/metin/kalabalık test et; aura/ruh slot ve stat çakışmasını dene; tools/emblem_sim.py çıktısını karşılaştır.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **BUILD-05**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.

## Main üzerine taşıma — 12 Ekim 2026

#9 merge edildikten sonra yalnız mühür temel commitleri güncel main üzerine
rebase edildi. UI zinciri bu PR'ın diff'inde yoktur. Katalog kontrolü normal ve
optimize Python'da geçti: 24 mühür / 4 ekol, CRC32 `680bed15`; üç çıktı byte eşleşir.
MSVC Release izole native CTest açık/kapalı **2/2 geçti**; mevcut altı migration
kopyası salt okunur kontrolde doğrulandı. Yeni head'in Linux/MariaDB CI sonucu
PR açıklamasında kaydedilir; bu testler canlı motor kabulü değildir.

[OVERHAUL_DECISIONS](../design/OVERHAUL_DECISIONS.md) K1–K8 bağlayıcıdır.
`catalog-v1.json` ve 3/6 eşik maskeleri prototip temelidir; v2 tasarım kataloğu
ayrı kalır, K7 sayısal rezonans davranışı motor entegrasyonunda uygulanacaktır.
Temel çekirdek oyuna bağlanmadı, üretim `ENABLE_EMBLEM_V2` açılmadı.
CI kapsamı Linux game/db ve MariaDB olarak korunur; katalog/native testler
bu teslimde yerel çalıştırılır. Claude'un düşük öncelikli JSON hata mesajı,
bozuk katalog test çeşitliliği ve runtime CRC notları sonraki entegrasyonda açıktır.
FAZ 5 tamamlanmadı; temel dilim yeni head review'ını bekler.
