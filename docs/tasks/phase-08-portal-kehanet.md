# FAZ 8 — Kadim Geçitler ve Kehanetler

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 5, 7. Master plan kapsamı: §9–10; plan rezervasyonu 011.
Branch: `codex/phase-8-portal-kehanet`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 8-INSTANCE Portal yaşam döngüsü

**İş:** CDungeonManager instance temeliyle yaklaşık 15 harita havuzu, rastgele mob seti, %100 ilerleme ve boss spawn uygula.

**Kabul kriterleri:**

- [ ] Büyük P350/Mistik P500/Elit P650 kapıları sunucudadır; tek boss spawn olur; instance kapanışında event/state temizlenir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] 2.000 mob/%10 metin hedefini ölç; aynı anda son kesimleri yap; disconnect, ölüm, grup ayrılma ve instance timeout dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 8-KADEME Ölçekleme ve drop

**İş:** Kademe +1/+N, 25 elit, kademeden bağımsız Süper-Elit, infüzyon ve 1–3 modifikatör kur; HP Seçenek A uygula.

**Kabul kriterleri:**

- [ ] HP int32 sınırındadır; direnç/hasar azaltma ara sonuçları taşmaz; kademe kilidi işler; Süper-Elit olasılığı kademe ile artmaz.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Düşük/yüksek/uç kademede HP/hasar ölç; kilit ve üst üste infüzyon dene; Süper-Elit olasılığını sabit seed ile kıyasla.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 8-KEHANET Tek kullanımlık ödüller

**İş:** İçerik hedefinden kalıcı iki teklif, açık maliyet/bedel, ilerleme ve refine/drop/sandık hook'larını kur; kör otomatik roll ekleme. Portal/prophecy kayıt migration'ı için plan numarasını geliştirme sırasına göre güncelle.

**Kabul kriterleri:**

- [ ] Etki bir kez tüketilir; ödül ve materyal atomiktir. Portal 011, sonraki sefer FAZ 11 için 012 ayrıldı; migration bağımlılığı bu sırayla doğrulanır.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Aynı sandığı/refine paketini tekrar gönder; eşzamanlı iki hook, DB hatası ve restart dene; yeni migration zincirini boş DB'de baştan uygula.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **CONTRACT-08**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
