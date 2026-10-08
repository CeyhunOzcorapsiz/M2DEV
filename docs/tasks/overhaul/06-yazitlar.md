# Revizyon 06 — Göksel Yazıtlar

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 05 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

Mitik düğümler; atomik iki teklif; 4 aile ve 16 Odak; Yazıt Kalemi; beceri seviyesi 50/ustalık.

## Kabul kriterleri

- [ ] Saldırı 4/buff 3 yuva; aynı pasif tekrarlanmaz; aktif çekirdek şartı sunucuda.
- [ ] DB teklifi relog/tekrar istekte değişmez ve tek kez tüketilir.
- [ ] 41–50 güç tablosu ve paketleri iki uçta uyumlu; CD/HP/hedef tavanları.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Teklif sırasında bağlantı kes, aynı paketi tekrar gönder, eşzamanlı üret/sil.
- [ ] Her aile/ekol, gri sebep, HP %20 tabanı, çok vuruş yasağı, seviye 40/41/50 sınırları.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 6 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
