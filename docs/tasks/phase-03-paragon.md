# FAZ 3 — Paragon ve Yıldız Haritası

Durum: Planlandı; uygulama ve review henüz yapılmadı.
Bağımlılık: 1. Master plan kapsamı: §2–3; migration 006.
Branch: `codex/phase-3-paragon`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## 3-VERİ Paragon kalıcılığı

**İş:** ENABLE_* altında migration 006, Paragon EXP/seviye/puan ve dört sayfalı build kayıtlarını oluştur; CG/GC aktarımını tamamla.

**Kabul kriterleri:**

- [ ] P0–P1000 sınırı, 32-bit ara sonuçlar ve DB tipleri güvenlidir; iki migration kopyası aynıdır; relog/kanal değişimi aynı veriyi yükler.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] P0/P1/P999/P1000 ve fazla EXP dene; kaydet, yeniden başlat, kanal değiştir; kısa/bozuk build blob yükle.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 3-BUILD Dört sayfa ve seçim

**İş:** Master plan §2'deki dört sayfa/16 stat, seviye başına +2 Saldırı Değeri ve sayfa başına bir puanı uygula. Üç build profili, ilk üç ücretsiz reset ve sonrasında Paragon Mühürü maliyetini sunucuda yönet; UI'da puan ve tavanları göster.

**Kabul kriterleri:**

- [ ] Puan iki kez harcanamaz; reset/load güvenlidir; toplam bonus tavanları aşılmaz; eksik/invalid alt komut reddedilir.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Bir puanı iki paketle harca; negatif/fazla puan, invalid sayfa, kayıtlı build ve reset maliyetlerini dene; statları beklenenle karşılaştır.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.

## 3-KAPI Yıldız ve içerik kapıları

**İş:** Yıldız Haritası'nın EXP ve node önkoşullarını Paragon'a bağla; her altı seviyede bir puan (P1000'de 166) ve taşla en fazla +10 uygula. Dört takımyıldız, SkillLevel/Exclusive/Caps config ve P25/50/150/250/350/500/650/1000 içerik kapılarını merkezileştir. P1000 sonrası EXP Yıldız Tozu/kozmetiğe dönüşür.

**Kabul kriterleri:**

- [ ] Eski mastery verisi için dönüşüm kararı belgeli ve kayıpsızdır; node bitset sanitization sürer; kapılar sunucuda doğrulanır.
- [ ] Yeni sistem ENABLE_* altında; CG/GC ve sunucu doğrulaması tamam; migration gerekiyorsa iki kopya aynı.
- [ ] Derleme/migration kanıtı ve Claude yerel review sonucu PR'da; çalıştırılmayan testler açıkça yazıldı.

**Elle test listesi:**

- [ ] Kapının bir altı/tamı seviyesinde dene; istemci bypass paketi gönder; eksik node önkoşulu, boş/kısa blob ve kanal değişimi dene.
- [ ] _start_server.bat ile ilgili akışı aç; yeni syserr hatası olmadığını kontrol et.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)

