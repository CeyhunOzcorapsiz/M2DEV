# Revizyon 04 — Mühür Kasası

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 03 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

Karar kaynağı: [K9–K19](../../design/OVERHAUL_DECISIONS.md), Issue #21; eski çelişen kurallar iptal.

## Kapsam

DS pencere/ızgarasını mühür envanterine dönüştür; DS item telafisi ve mühür besleme alanları.

## Uygulama dilimleri ([K20, #36](https://github.com/CeyhunOzcorapsiz/M2DEV/issues/36))

1. Mühür Tozu (59000) ve DS→Toz dönüşümü (013): item başına tek telafi, Malzeme Deposu'na yatırım, tam arşiv. [Teslim](../../reference/SEAL_DUST.md).
2. ITEM_EMBLEM (111 mühür), 14 yuva (eski DS deste bölgesi), tam-set sunucu doğrulaması, Kasa penceresi (DS envanteri), K21 ilk-takışta bağlanma, DS kapatma. [Teslim](../../reference/SEAL_VAULT.md).
3. Besleme (+0→+5, deterministik toz+yang), Arındırma (mühür→toz, bağlıda yarı), Kilit; ekol mühürü beslemede bağlanır. [Teslim](../../reference/SEAL_VAULT.md#besleme-arındırma-kilit-3-dilim).
4. Dizilimler: 3 isimli dizilim, item kimliği referanslı, tam-set doğrulamalı ve yer kontrolü önceden yapılır. [Teslim](../../reference/SEAL_VAULT.md#dizilimler-4-dilim).

## Kabul kriterleri

- [ ] Her DS item ID için tek telafi kaydı; tekrar migration/relog ödül çoğaltmaz.
- [ ] ITEM_EMBLEM, attr/socket alanları ve paket sürümü tanımlıdır.
- [ ] 6 sınıf/3 yemin/4 hatıra/1 yoldaş rolü yuvası sunucuda doğrulanır.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

- [ ] K9: en fazla bir Ağır Yemin; sabit besleme, roll yok. K10 Hatıra hesap geneli/ticaretsiz ve kademe upgrade.
- [ ] K11 rol yeteneği değişir, pet stat/EXP çarpanı yok; toplam 14 slot sözleşmesi iki uçta eşleşir.

## Elle test

- [ ] DS destesi takılı, depo/ticaret/posta içindeki itemlarla veri kopyası dönüşümü.
- [ ] Önce/sonra item ve toz muhasebesi, yetersiz alan ve rollback provası.

- [ ] 14 slot sınırları, ikinci Ağır Yemin reddi, Hatıra farklı karakter/kademe/tekrar boss; rol değişimi.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 4 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
