# FAZ 9 — Zindan ve Ödül Sandıkları

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 8. Master plan kapsamı: §17–18.
Branch: `codex/phase-9-zindan-merdiveni`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 9-ZİNDAN İçerik merdiveni

**İş:** Taliko, Zodyak Çölü, Maymun Vadisi/Tanrı, Kahraman Razador/Nemere/Jotun, Takım Seferi ve Nalantir uyarlamasını dungeon+quest ile ekle.

**Kabul kriterleri:**

- [ ] P350/P500/P650/P1000 ve direnç kapıları doğrulanır; Taliko ölümde yenilenir; P1500 referansı P1000+ kapsamına karar verilerek belgelenir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Her zindanda kapı/bilet/grup/ölüm/başarı test et; düşük dirençle gir; ödül ve tekrar giriş cooldown'unu dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 9-SANDIK Bounty

**İş:** Dünya/Zindan/Portal/Kahraman sandık hedeflerini ve ödüllerini quest/TriggerProgress ile kur.

**Kabul kriterleri:**

- [ ] Aynı anda yalnız bir sandık aktiftir; iptal yerine yok etme kuralı işler; ödül tek seferliktir; Kahraman Mistik Aura havuzu doğrudur.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] İkinci sandığı aç, yok et ve yeniden başlat; aynı kesimi/sandık bitirişini tekrarla; relog/kanal değişimi sonrası sayaç kontrolü yap.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 9-QOL Zindan bilgi penceresi

Mevcut katalog modernizasyonu ve tipli protokol UI-03'te hazırlanır:
[UI-03](ui-03-dungeon-journal.md). Bu, yeni merdiven/quest/battlepass bağlantısının
veya FAZ 9'un tamamlandığı anlamına gelmez; aşağıdaki kriterler ayrıca uygulanır.

**İş:** Dungeon info ve battle pass dungeon hook'unu yeni merdivene bağla; katlar arası gecikme ayarını ekle.

**Kabul kriterleri:**

- [ ] UI gereksinimleri sunucunun kapılarıyla aynıdır; battle pass tek bir başarı sayar; ışınlanma gecikmesi ayarı güvenlik kontrollerini atlamaz.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Pencere ile gerçek giriş koşullarını karşılaştır; ayarı aç/kapat; kat atlama ve çift tamamlanma paketini dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)


## Video kaynaklı ek kabul

Bu fazda [DESIGN-01](design-01-nihor-video-modernization.md) içindeki **ROUTE-02, JOURNEY-09 ve OBSERVE-12**
işlerinin kabul kriterleri ve elle testleri de uygulanır. Rakip sayı/isimleri
kaynak referansıdır; yeni uygulama ölçütü VISION.md ve özgün seçim/bedellerdir.
Bu ek plan hiçbir görevin runtime kabulünü tamamlamaz.
