# Hatıralar (Revizyon 05, K10 + K22)

Flag: `ENABLE_MEMORIES`, sunucuda ve istemcide varsayılan **OFF**. İstemcide `ENABLE_MATERIAL_STORAGE` ve `ENABLE_SEAL_VAULT` gerektirir.

## Kurallar

- Bir **boss ailesinin** hesaptaki herhangi bir karakterle ilk kesimi, o Hatırayı **hesap geneli** açar (`player.account_memory`, 017).
  - Partide, 50 m içindeki üyelerin hesaplarına da açılır.
- Karakter başına 4 yuva vardır; takılı Hatıralar karakter quest flag'lerinde tutulur.
  - Aynı Hatıra iki yuvaya takılamaz. Değiştirme savaştan 5 sn sonra yapılabilir.
- Her Hatıra iki parçalı tema pasifi verir (K22 tablosu). Değerler kademeye göre artar: Normal/Usta/Efsane.
  - Kademe, boss'un kesildiği zindanın zorluğudur (K25 `d.set_difficulty`): zindan dışında Normal. Kayıt yalnız yükselir.
- **Uygulama:** Pasifler 1 saatlik affect'lerdir; girişte, değişiklikte ve boss kesimlerinde yenilenir. Flag kapatılırsa en geç bir saat içinde kalır, kalıcı iz bırakmaz.
- **Yükleme ve yazma:** Login'de async yüklenir; yükleme bitmeden gelen istek `NotLoaded` ile reddedilir. Açılış async ve idempotent bir upsert ile yazılır (`GREATEST`).
- **Arayüz:** Mühür Kasası'ndaki **Hatıralar paneli** düğmesi açar. 16 Hatıra, kademeleri, değerleri ve 4 yuva gösterilir.

## Boss aileleri

| # | Hatıra | Boss vnum'ları | Pasif |
|---|---|---|---|
| 0 | Ork Reisi | 691–693 | Orklara karşı güç, normal vuruş direnci |
| 1 | Gölge Lideri | 791–796 | Mistiklere karşı güç, karanlık direnci |
| 2 | Veba Taşıyıcı | 993 | Böceklere karşı güç, zehir azaltma |
| 3 | Şeytan Kral | 1091–1096 | Şeytanlara karşı güç, karanlık direnci |
| 4 | Buz Cadısı | 1191–1192 | Buz canlılarına karşı güç, buz direnci |
| 5 | Kaplan Hayaleti | 1304–1309, 1334 | Ölümsüzlere karşı güç, rüzgâr direnci |
| 6 | Dokuz Kuyruk | 1901–1906 | Hayvanlara karşı güç, büyü direnci |
| 7 | Örümcek Kraliçe | 2091–2094 | Böceklere karşı güç, zehir azaltma |
| 8 | Dev Kaplumbağa | 2191–2192 | Çöl canlılarına karşı güç, toprak direnci |
| 9 | Alev Kral | 2206–2207 | Ateş canlılarına karşı güç, ateş direnci |
| 10 | Kızıl Ejderha | 2291 | Canavarlara karşı güç, kritik direnci |
| 11 | Hayalet Ağaç | 2306–2307 | Ölümsüzlere karşı güç, şimşek direnci |
| 12 | Generaller | 2492, 2493, 2495 | Canavarlara karşı güç, delici vuruş direnci |
| 13 | Azrael | 2591, 2595, 2597, 2598 | Şeytanlara karşı güç, şimşek direnci |
| 14 | Gnoll Lordu | 3090–3091 | Hayvanlara karşı güç, normal vuruş direnci |
| 15 | Devler | 3190, 3191, 3290 | Canavarlara karşı güç, büyü direnci |

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/emblem_engine/memory_tests.cpp`: her boss tek aileye ait, kademeler artıyor, düşürme yok, paket | ✅ |
| `tools/ci/check_memories.py` (017, izole MariaDB 13 tam zincir) | ✅ |
| Point id'lerinin `EPointTypes` ile eşleşmesi (derleme zamanı `static_assert`) | ✅ |
| MSVC game, flag açık ve kapalı | ✅ |

## Açık canlı testler

- [ ] Bir boss'u kes: Hatıra açılmalı; aynı hesabın diğer karakterinde relog sonrası açık görünmeli.
- [ ] 4 yuvaya tak: karakter penceresinde ilgili bonuslar görünmeli. Aynı Hatıra ikinci yuvaya takılamamalı.
- [ ] Savaş sırasında değiştirme reddedilmeli.
