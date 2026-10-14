# Pazar Aynası+ fiyat geçmişi (Revizyon 10, 2. dilim)

Flag: `ENABLE_MARKET_HISTORY`, sunucuda ve istemcide varsayılan **OFF**. İstemcide `ENABLE_MATERIAL_STORAGE` ve `ENABLE_SEAL_VAULT` gerektirir (paket bloğu).

Karar: K21 §5. Pazarda fiyat geçmişi (7/30 gün, medyan ve hacim) gösterilir.

## Ne yapar

- **Kayıt:** Tamamlanmış her offline dükkân satışı `player.market_price_history` tablosuna (015) yazılır: vnum, adet, fiyat, zaman.
  - Kayıt, ilan sahiplenilip ödeme yapıldıktan **sonra**, async bir `INSERT` ile yapılır.
- **Geçmiş isteği:** Pazar arama sonuçlarındaki her satırda **Geçmiş** düğmesi vardır. Sunucu son 30 günün satışlarını async sorguyla okur (en fazla 5.000 satır, `(vnum, sold_at)` indeksi) ve gün başına **alt medyan birim fiyatı** ile satış adedini döndürür.
  - Medyan kullanılır, ortalama değil: tek bir saçma fiyatlı satış gösterilen fiyatı oynatamaz (birim testli).
  - İstemci aynı veriden 7 ve 30 günlük özeti gösterir: "Mühür Tozu birim fiyat · 7 gün: medyan 1.250, 34 satış · 30 gün: medyan 1.180, 140 satış".
- **Hız sınırı:** Oyuncu başına saniyede bir istek. Yanıt geldiğinde karakter PID ile yeniden bulunur; arada çıkış yapılırsa yanıt atılır.
- **Paket:** CG `0x03B0` (13 B), GC `0x03B1` (344 B, en fazla 30 gün).

## Henüz yok

- Fiyat alarmı ve kayıtlı arama.
- Alım Emri (talep panosu → Posta Kutusu) [KRİTİK, atomik eşleşme].
- Mühür ve taslak filtreleri.
- Satış vergisi ve ilan ücreti (K21 yutakları).

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/market_history`: günlük alt medyan, hacim, pencere, bozuk satır, paket | ✅ |
| `tools/ci/check_market_history.py` (015, izole MariaDB 13 tam zincir): pencere sorgusu, birim fiyat, CHECK kısıtları | ✅ |
| MSVC game, flag açık ve kapalı | ✅ |

## Açık canlı testler

- [ ] Bir eşyayı farklı fiyatlarla birkaç kez sat ve al; Geçmiş medyanı ve adedi doğru göstermeli.
- [ ] Hızlı tıklamada saniyede birden fazla sorgu gitmemeli.
