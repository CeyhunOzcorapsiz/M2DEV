# Revizyon 10 — Sosyal ve QoL

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 09 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

Karar kaynağı: [K9–K19](../../design/OVERHAUL_DECISIONS.md), Issue #21; eski çelişen kurallar iptal.

## Kapsam

Pazar sohbeti/flood; grup bulucu/loot; build profilleri; yoldaş rolleri; görev hedefleri; pazar alarmı/geçmiş; gardırop; başarımlar ve ücretsiz sezon.

## Uygulama dilimleri

1. `ENABLE_BASE_LOOT` (K18): herkese otomatik yang; sahip olunan malzeme ve mühür doğrudan çantaya. [Teslim](../../reference/BASE_LOOT.md).
2. Malzemenin doğrudan Malzeme Deposu'na gitmesi; Ganimet sohbet sekmesi.
3. Pazar Aynası+ fiyat geçmişi (015, medyan ve hacim). [Teslim](../../reference/MARKET_HISTORY.md). Sırada: alarm, Alım Emri → Posta Kutusu, sohbet sekmeleri ve flood.
4. `ENABLE_SHOUT_GUARD`: aynı ilan (büyük/küçük harf, rakam ve noktalama yok sayılır) 2 dakika içinde tekrar bağırılamaz; otomatik bağırma spam'ine karşı.
5. `ENABLE_ACHIEVEMENTS` (K26): 23 başarım, güç vermeyen ödüller. [Teslim](../../reference/ACHIEVEMENTS.md).
6. Build profilleri, başarımlar, gardırop, ücretsiz sezon.

## Kabul kriterleri

- [ ] Plan §7–8 maddeleri ayrı alt checklist ile kapanır; gösterilmeyen sistem hazır etiketi almaz.
- [ ] Sunucu kontrollü buff/profil/satış/auto-yang; atomik ekonomi ve istismar limitleri.
- [ ] Kozmetik güç vermez; hedef/kilit nedeni ve kaynak TR/EN görünür.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

- [ ] K18 otomatik ganimet herkese temel özellik, pet role kilidi yok; ENABLE_LOOT_FILTER kategori/nadirlik.
- [ ] Malzeme Deposu'na materyal, Ganimet sohbet özeti; Toplayıcı yalnız menzil/öncelik.
- [ ] K19 ücretsiz hesap geneli efekt stilleri arşivi/önizleme, stat değişmez.

## Elle test

- [ ] Flood/spam, engelleme ve yanlış alıcı; profil değişiminde cooldown/harita sınırlaması.
- [ ] Alarm/arama/birim fiyat, loot kuralı ve auto-yang yanlış filtre kurtarma.
- [ ] Yeni/geri dönen oyuncu ve hesap geneli kozmetik/başarım tekrarları.

- [ ] Petsiz/petli/rol değişmiş toplama; filtre/öncelik/depoda yer yok ve tekrar item alma yarışı; ana sohbet boğulmaz.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 10 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
