# Revizyon 07 — Zanaat Rotası

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 06 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

Eşya bütçesi, tek satır inceltme, bozulma olmaması, kürler; tarif/eksik malzeme/kaynak bağlantısı.

## Kabul kriterleri

- [ ] Sonuç aralığı ve maliyet önceden görünür; eşya kalıcı bozulmaz.
- [ ] Maliyet ve sonuç tek atomik işlem; antiflag/slot/sahiplik/etkilenen satır doğrulanır.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Bütçe sıfır, yetersiz malzeme, eşya taşıma/ticaret yarışı, retry/relog.
- [ ] Tek satır değişir; kaynak bağlantıları ve ekonomi simülasyonu doğrulanır.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 7 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
