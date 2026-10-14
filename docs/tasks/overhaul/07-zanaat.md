# Revizyon 07 — Zanaat Rotası

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 06 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

Karar kaynağı: [K9–K19](../../design/OVERHAUL_DECISIONS.md), Issue #21; eski çelişen kurallar iptal.

## Kapsam

Eşya bütçesi, tek satır inceltme, bozulma olmaması, kürler; tarif/eksik malzeme/kaynak bağlantısı.

## Uygulama dilimleri

1. `ENABLE_CRAFT_ROUTE`: yükseltmede kırılma ve düşme yok; İlerleme Puanı ve garanti (K14). [Teslim](../../reference/CRAFT_ROUTE.md).
2. Isıl İşlem 0–10 ve T1–T7.
3. Efsun inceltme: eşya başına 10'luk bütçe (016), aralık önceden gösterilir, değer düşmez. [Teslim](../../reference/ATTR_REFINE.md). Sırada: tarif ve kaynak bağlantıları.

## Kabul kriterleri

- [ ] Sonuç aralığı ve maliyet önceden görünür; eşya kalıcı bozulmaz.
- [ ] Maliyet ve sonuç tek atomik işlem; antiflag/slot/sahiplik/etkilenen satır doğrulanır.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

- [ ] K14 tek Isıl İşlem 0–10 ekseni; temel stat/efsun birlikte büyür, kırılma/düşme yok.
- [ ] Başarısızlık İlerleme Puanı, dolunca sonraki deneme garanti; kötü inceltmede eski değer korunur/bütçe harcanır.
- [ ] T1–T7; T6–T7 yalnız Efsane kaynaklarında; katsayı/pity ekonomi verisinden doğrulanır.

## Elle test

- [ ] Bütçe sıfır, yetersiz malzeme, eşya taşıma/ticaret yarışı, retry/relog.
- [ ] Tek satır değişir; kaynak bağlantıları ve ekonomi simülasyonu doğrulanır.

- [ ] Başarısız upgrade/eski değer korunması/pity garanti, eşzamanlı deneme ve materyal tüketimi; T6–T7 kaynak kontrolü.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 7 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
