# Revizyon 01 — Temizlik-2

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 00 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

LC_Is dalları ve TR/EN dışı dil kullanımını eşdeğer davranışla temizle; kullanılmayan item_proto satırları ve monark/piyango/evlilik altyapısını çağıranlarıyla ayır.

## Kabul kriterleri

- [ ] Her kaldırma için çağrı/veri envanteri vardır; dinamik tüketiciler dahil doğrulanır.
- [ ] Kullanılan vnum veya oyuncu verisi kaybolmaz; uygulanmış migration değişmez.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] TR/EN yeni karakter ve mevcut karakterle giriş, görev, eşya adlarını kontrol et.
- [ ] DB kopyasında item sayıları ve ilişkileri önce/sonra karşılaştır; geri dönüşü dene.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 1 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
