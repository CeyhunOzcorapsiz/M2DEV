# Revizyon 08 — İçerik

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 07 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

1–300 rehberli rota; Paragon/mitik düğümler; Rota Sözleşmeleri; zorluklar; geçitler; lonca baskını ve dünya olayları.

## Kabul kriterleri

- [ ] İki kalıcı sözleşme teklifi, net hedef/süre/ödül; otomatik çekiliş yok.
- [ ] 5–12 dakika zindan hedefi ve 60–90 dakika rehberli rota telemetriyle ölçülür.
- [ ] Ödül ledger/idempotency, parti sahipliği ve zor içerik ekonomisi doğrulanır.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Solo/parti, disconnect/yeniden giriş, boss aynı tick ölümü ve tekrar ödül.
- [ ] Her zorluk/ekol ile süre ve maliyet; haftalık sıfırlama sınırları.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 8 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
