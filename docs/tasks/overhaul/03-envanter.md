# Revizyon 03 — Envanter

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 02 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

4 sayfa/uint16 grid; ekipman pos dönüşümü; kategori/sıralama; malzeme ve hesap deposu; Posta Kutusu.

## Kabul kriterleri

- [ ] Paket ve slot aralıkları iki uçta uyumlu; negatif/taşan/başkasına ait slot reddedilir.
- [ ] Migration numarası PR açılırken sıradaki boş numaradır; [K1](../../design/OVERHAUL_DECISIONS.md) uygulanır, rezervasyon yoktur.
- [ ] Atomik taşıma ve DB etkilenen satır kontrolü; item kaybı/dupe yok.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Gerçek veri kopyasında her item ID/adet/konum önce/sonra karşılaştır.
- [ ] Dolu çanta, çok hücreli eşya, antiflag, eşzamanlı posta/depo/sıralama ve relog.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 3 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
