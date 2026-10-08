# Revizyon 04 — Mühür Kasası

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 03 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

DS pencere/ızgarasını mühür envanterine dönüştür; DS item telafisi ve mühür besleme alanları.

## Kabul kriterleri

- [ ] Her DS item ID için tek telafi kaydı; tekrar migration/relog ödül çoğaltmaz.
- [ ] ITEM_EMBLEM, attr/socket alanları ve paket sürümü tanımlıdır.
- [ ] 6 sınıf/4 aura/4 ruh/1 yoldaş yuvası sunucuda doğrulanır.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] DS destesi takılı, depo/ticaret/posta içindeki itemlarla veri kopyası dönüşümü.
- [ ] Önce/sonra item ve toz muhasebesi, yetersiz alan ve rollback provası.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 4 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
