# Revizyon 09 — Grafik ve dünya

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 08 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

GFX-03 → 01 → 04 → 02 → 05; merkez şehir, kooperatif olaylar ve kamera; mevcut lisanslı asset dönüşümü.

## Kabul kriterleri

- [ ] Aynı sahne/donanımda önce/sonra FPS, frametime ve bellek kanıtı.
- [ ] Telegraph efekt bütçesi tarafından kapatılmaz; UI post-process dışında.
- [ ] 1000 oyuncu/60 FPS hedeftir, ölçülmeden başarı sayılmaz; asset kaynak/lisans listesi.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Yoğun şehir/boss sahnesi, düşük/yüksek profil, eski görünüm kapalı profil.
- [ ] Device reset/harita değişimi, boss işaretleri, kamera ve düşük VRAM.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 9 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
