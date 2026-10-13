# Zanaat Rotası (Revizyon 07), 1. dilim: kırılma ve düşme yok

Flag: `ENABLE_CRAFT_ROUTE`, sunucuda varsayılan **OFF**. İstemci değişikliği gerekmez.

Karar: K14. Eşya ilerlemesi tek eksende ilerler ve geri gitmez. Nihor'daki kırılma, değer düşüşü ve "slots bricked" sayacının karşılığı yoktur.

## Kurallar

- Normal yükseltmede (`DoRefine`) ve kâğıtlı yükseltmede (`DoRefineWithScroll`) başarısız deneme eşyayı **asla yok etmez ve seviyesini düşürmez**.
  - Eski akışta normal yükseltme başarısız olunca eşya siliniyordu; bazı kâğıtlar eşyayı bir seviye düşürüyordu.
- Başarısız denemenin malzemesi, yang'ı ve kâğıdı yine harcanır.
- Başarısız deneme, o adımın başarı şansı kadar **İlerleme Puanı** ekler (en az 1, en fazla 100).
  - Puan 100'e ulaşınca o adımdaki bir sonraki deneme **garanti** başarılıdır.
  - Başarı puanı sıfırlar.
  - Örnek: %30'luk bir adım en geç 5. denemede tutar; %1'lik adım en geç 101. denemede.
- Puan karakter ve adım başına (`craft_route.pity_<adım>`) quest flag olarak tutulur; relog ve kanal değişiminde korunur.
- Oyuncu her başarısızlıkta puanını sohbet satırında görür ("İlerleme Puanı 60/100").
- Log: başarısız ama korunan deneme `ItemLog`'a `REFINE FAIL KEPT` olarak yazılır.
- **Ekonomi:** Kırılma artık bir yutak (sink) değil; yerini harcanan malzeme ve yang alıyor. Koruma kâğıtları (kutsama kâğıdı, büyülü taş) bu flag açıkken gereksizleşir; kaynak tablolarından çıkarılmaları içerik işidir.

## Henüz yok (sonraki dilimler)

- Isıl İşlem 0–10 tek ekseni (temel stat ve efsunun birlikte büyümesi) ve T1–T7 kademeleri. T6–T7 yalnız Efsane kaynaklarından gelecek.
- Efsun inceltme: eşya bütçesi, tek satır, sonuç aralığı önden gösterilir, kötü sonuçta eski değer korunur.
- Tarif kartında eksik malzeme ve kaynak bağlantısı.

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/craft_route`: puan kazancı ve kırpma, garanti, en kötü durum sınırı, flag adları | ✅ |
| MSVC game, flag açık ve kapalı | ✅ |

## Açık canlı testler

- [ ] Normal ve kâğıtlı yükseltmede başarısızlık: eşya ve konumu korunmalı; malzeme ve yang düşmeli; puan artmalı.
- [ ] Puan 100'de bir sonraki deneme kesin tutmalı ve puan sıfırlanmalı. Relog ve kanal değişiminden sonra puan korunmalı.
- [ ] Flag kapalıyken eski davranış (silme ve düşürme) aynı kalmalı.
