# Revizyon 06 — Hüner Damgaları

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 05 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

Karar kaynağı: [K9–K19](../../design/OVERHAUL_DECISIONS.md), Issue #21; eski çelişen kurallar iptal.

## Kapsam

K12: saldırı becerisi başına üç kademe; her kademede iki deterministik seçenekten biri. Mitik düğümler; 4 aile; yang + Hüner Mürekkebi ile yeniden seçim; player_skill_mark; K6 +2 Ustalık/tavan 50; K19 görsel değiştiriciler.

## Uygulama dilimleri

1. `ENABLE_SKILL_MARKS`: 3×2 deterministik damga, `player_skill_mark` (014), taslak/mürekkep item'ları (K21), etkiler mühür motoru üzerinden, istemci penceresi. Kademe kilitleri şimdilik beceri seviyesi (20/30/40). [Teslim](../../reference/SKILL_MARKS.md).
2. K6 Ustalık Yazıtı: +2 etkin seviye, tavan 50; kayıtlı seviyeler 40'ta kalır. [Teslim](../../reference/SKILL_MARKS.md#ustalık-yazıtı-k6-2-dilim).
3. Yıldız Haritası mitik düğümleri ve K19 görsel katmanları.

## Kabul kriterleri

- [ ] Saldırı becerisinde 3×2 seçim; kademe kilidi/tek seçim/aktif çekirdek şartı sunucuda; rastgele pasif/üretim yok.
- [ ] player_skill_mark seçimi ve yeniden seçim maliyeti atomik/idempotent; tekrar paket tek kez ücretlenir.
- [ ] 41–50 güç tablosu ve paketleri iki uçta uyumlu; CD/HP/hedef tavanları.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

- [ ] Damga aileleri K19 katmanlarına bağlanır; bir beceride üç damga görünür, 14 kıvılcım/ekran bütçesi aşılmaz.

## Elle test

- [ ] Seçim sırasında bağlantı kes, aynı paketi tekrar gönder; eşzamanlı seç/yeniden seç, kapalı kademe ve yetersiz yang/mürekkep.
- [ ] Her aile/ekol, gri sebep, HP %20 tabanı, çok vuruş yasağı, seviye 40/41/50 sınırları.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 6 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
