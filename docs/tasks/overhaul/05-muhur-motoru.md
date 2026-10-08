# Revizyon 05 — Mühür motoru

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 04 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

ENABLE_EMBLEM_V2; önce savaşçı 24 mühür, sonra diğer 12 ekol; 16 çekirdek/ortak destekler; rezonans, aura/ruh/yoldaş; Arts kusurları ve simülatör.

## Kabul kriterleri

- [ ] 96 mühür davranışı veriyle eşleşir; tek çekirdek/tekrar ID yasağı/3 ve 6 rezonans yığılmaması.
- [ ] Hesaplanmış tamsayılar değiştirilir; paylaşılan CSkillProto mutasyona uğramaz.
- [ ] Ölüm/warp/logout ve VID yeniden kullanımı güvenli; proc özyinelemesi ve PvP yok.
- [ ] art_hud/art_vfx aktarımı yeni tipli CG/GC tasarımına geçirilir; chat command eklenmez.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Her handler ON/OFF birim testi, kuklada gerçek hasar ve simülasyon karşılaştırması.
- [ ] Boss/metin çekilmez, bağışıklık korunur; aura/ruh/6 rezonans tavanları.
- [ ] Her ekol en az bir önceden tanımlı içerik senaryosunda ilk 3; ölçüm yapay sıralamaya zorlanmaz.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 5 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
