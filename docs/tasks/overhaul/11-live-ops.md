# Revizyon 11 — Live-ops

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 10 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

Yedek/restore, izleme, ekonomi raporu, bot/GM araçları, sürümlü yamalayıcı ve beta/lansman.

## Uygulama dilimleri

1. `tools/ops/m2ops.py`: yedek, ölçülmüş geri yükleme provası, sağlık ve syserr alarmı, günlük ekonomi raporu ve enflasyon alarmı. [Teslim](../../reference/OPS.md).
2. `m2ops audit`: GM komut denetimi, ticaret ile RMT işaretleri, hile log sayıları. [Teslim](../../reference/OPS.md). Sırada: oyun içi GM paneli, hareket kalıbı tabanlı bot tespiti.
3. Sürümlü yamalayıcı, yük testi, beta planı.

## Kabul kriterleri

- [ ] Restore provası ölçülmüş; sağlık/ekonomi alarmı gerçek hata ile tetiklenir.
- [ ] 2 hafta kapalı beta ekonomi telemetrisi ve izole 1000 sentetik istemci yük testi.
- [ ] Alfa → sıfırlamalı kapalı beta → kalıcı açık beta → lansman; barındırma kararı kullanıcıda.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Yedekten ayrı ortama dönüş, hatalı yama geri alma, izleme kesintisi.
- [ ] GM yetki ve işlem günlüğü; bot yanlış pozitifleri; beta veri koruma provası.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 11 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
