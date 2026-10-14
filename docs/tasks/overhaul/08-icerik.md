# Revizyon 08 — İçerik

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 07 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

Karar kaynağı: [K9–K19](../../design/OVERHAUL_DECISIONS.md), Issue #21; eski çelişen kurallar iptal.

## Kapsam

1–300 rehberli rota; Paragon/mitik düğümler; Rota Sözleşmeleri; zorluklar; geçitler; lonca baskını ve dünya olayları.

## Uygulama dilimleri

1. `ENABLE_CONTRACTS`: Rota Sözleşmeleri; deterministik günlük teklif, yeniden çekiliş yok. [Teslim](../../reference/CONTRACTS.md).
2. K17 kısa zindan motoru: `d.set_goal` aşama hedefi, sunucu sayacı, HUD, 1,5 sn otomatik geçiş. [Teslim](../../reference/DUNGEON_FLOW.md). Sırada: zindanların yeniden yazılması, Tekrar gir, bilet ve saatlik bütçe.
3. Zorluk kademeleri, mutatörler, K15 Direnç Eşiği, K10 Hatıralar.
4. Kadim Geçitler, Lonca Baskını, dünya olayları.

## Kabul kriterleri

- [ ] İki kalıcı sözleşme teklifi, net hedef/süre/ödül; otomatik çekiliş yok.
- [ ] K17 uygun ekipmanla Normal 1–3 / Usta 3–5 / Efsane 6–10 dakika; 60–90 dakika rehberli rota telemetriyle ölçülür.
- [ ] Ödül ledger/idempotency, parti sahipliği ve zor içerik ekonomisi doğrulanır.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

- [ ] Anahtar/sütun/kapı avı yok; HUD mob/metin/süre, 1,5 sn geçiş, parti bekle/ayar; hazır açık boss odası.
- [ ] Kısa tek mekanik, eritmek serbest; tek ödül ekranı/Tekrar gir, sunucu bilet/cooldown kontrolü.
- [ ] Mutatör opsiyonel ve sadece materyal/EXP; kademe/1/2–3/4–5 ligleri ve sınıf alarmı.
- [ ] Saatlik verim bütçesi, günlük tam ödül sonrası azalan getiri; Saat Yemini K17 süreleriyle.
- [ ] K15 Direnç Eşiği −%20/−%40/−%60, sıfır hasar yok; Paragon sadece erişim. K10 ilk/üst kademe boss Hatıraları.

## Elle test

- [ ] Solo/parti, disconnect/yeniden giriş, boss aynı tick ölümü ve tekrar ödül.
- [ ] Her zorluk/ekol ile süre ve maliyet; haftalık sıfırlama sınırları.

- [ ] Bekle/otomatik geçiş kapalı/açık, 1,5 sn zamanlama, tekrar giriş bilet/tekrar paket, günlük sınır ve saatlik kazanç.
- [ ] Direnç eşiğinin her kademesi, ilk kesim/upgrade/aynı hesap tekrar ödülü; solo/parti süre logları.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 8 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
