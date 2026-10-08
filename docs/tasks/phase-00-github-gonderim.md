# FAZ 0 — GitHub gönderimi

Durum: GitHub gönderimi tamamlandı; aşağıdaki kontroller teslim kaydında doğrulanır.
Bağımlılık: —. Master plan kapsamı: FAZ 0.
Branch: `codex/phase-0-github-gonderim`. Bu faz ayrı PR olarak açılır; Codex merge etmez.

## Kritik düzeltmeleri main'e aktar

**İş:** fix/phase-a-critical geçmişini --no-ff merge ile koru; kullanıcı tarafından istenen tek seferlik main push.

**Kabul kriterleri:**

- [ ] Merge commit'i iki parent içerir; offline shop ve starmap düzeltmeleri main'dedir; fix dalı remote'da korunur.

**Elle test listesi:**

- [ ] git log --graph ile merge'i ve GitHub main/fix SHA'larını karşılaştır.

## Referans ve plan arşivi

**İş:** PDF, REHBER_DATA_YEDEK.md, index_YEDEK.html ve önceki Claude oturumunun ham site çıktısını docs/reference/ altına al. Planı docs/MASTER_PLAN.md olarak ekle; eski blueprint'e yerine geçti notu ekle.

**Kabul kriterleri:**

- [ ] Dört referans dosyası açılır; PDF kaynakla aynı hash'tedir; root MD/HTML git mv geçmişi korunur; master plan kaynakla aynıdır.

**Elle test listesi:**

- [ ] GitHub'da dosyaları aç; PDF hash ve dosya boyutunu karşılaştır; eski blueprint'ten plan bağlantısını dene.


## Faz teslimi

- [ ] Her görevin kriteri ve elle testi PR açıklamasında sonuç/kanıt ile karşılanır.
- [ ] Ubuntu CI game+db ve MariaDB migration sonucu kaydedilir (FAZ 0 arşiv tesliminde henüz CI yoktu).
- [ ] İstemci MSVC, gereken quest ve sunucu açılış testi Claude yerel review'da raporlanır.
- [ ] Claude satır satır inceleme yapıp head SHA ile PR'a yorum yazar; merge kararı kullanıcıdadır.

[Master plan](../MASTER_PLAN.md) · [Görev dizini](README.md)

