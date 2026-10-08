# FAZ 7 — Pet ve Ustalık

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 3. Master plan kapsamı: §8; migration 009.
Branch: `codex/phase-7-pet-ustalik`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 7-PET Seviye ve kalıcılık

**İş:** Mevcut __PET_SYSTEM__ temelinde 1–500, serum tavanı, 10 stat ve 3 bonus için pet_data migration 009 oluştur; güvenli blob ve CG/GC ekle.

**Kabul kriterleri:**

- [ ] Lv100→500 serum kapısı ve stat puanları sunucudadır; en fazla üç bonus vardır; item/pet sahipliği ve kalıcılık doğrudur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Lv99/100/101/499/500, serum tekrar kullanımı, bonus reroll, pet değiştirme ve relog/kanal değişimi dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 7-AĞAÇ Ustalık ve yoldaş

**İş:** Rol ve bedel temelli özgün yollar tasarla; referansın 66 düğümünü ve maliyetlerini kopyalama; puan kaynağı pet seviyesi/rozet; Sefer Ustalığı slotu ve mühür çarpanı ekle.

**Kabul kriterleri:**

- [ ] Önkoşul/puan/node tavanı doğrulanır; blob uzunluğu kontrollüdür; çarpan ComputePoints'te tek kez uygulanır; gelecekteki Sefer slotu korunur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Dal önkoşulu atla, fazla puan ve bozuk mastery blob dene; reset/tak-sök/relog sonrası statları karşılaştır.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 7-ARTEFAKT Pet ekipmanı

**İş:** ITEM_PET_ARTIFACT, aynı türden tek item ve 3→5 Bel Çantası yuvası; Yoldaş Okuması otomatik toplamayı uygula.

**Kabul kriterleri:**

- [ ] Aynı tür çift takılmaz; portal drop tablosuyla veri sözleşmesi hazırdır; yasak/toplanamaz item ve envanter sınırları korunur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Aynı artefaktı iki slotta tak; Bel Çantası tekrarı ve dolu envanter dene; auto-loot mesafe/sahiplik/antiflag ve kanal geçişini test et.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **COMPANION-07**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
