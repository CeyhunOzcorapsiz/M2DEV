# Efsun inceltme (Revizyon 07, 2. dilim)

Flag: `ENABLE_ATTR_REFINE`, sunucuda ve istemcide varsayılan **OFF**. İstemcide `ENABLE_MATERIAL_STORAGE` ve `ENABLE_SEAL_VAULT` gerektirir (paket bloğu).

Kararlar: K4 ve K14. Tek satır inceltilir, sonuç aralığı önceden gösterilir, eşya bozulmaz ve hiçbir işlem mevcut değeri düşüremez.

## Kurallar

- **Hedef:** Çantadaki, takılı olmayan bir silah veya zırh; bonus satırlarından biri (0–4).
- **Önizleme:** Satır seçilince sunucu, o efsunun eşya türüne göre aralığını (`item_attr` tablosunda seviye 1 → o set için en yüksek seviye), mevcut değeri, bütçeyi ve bedeli gönderir.
- **İnceltme:** Aralıktan yeni bir değer atılır. Değer yalnız **yükselirse** yazılır; daha düşük gelirse eski değer korunur ve bütçe yine harcanır (K14).
- **Bütçe:** Eşya başına 10 deneme, `player.item_refine_budget` (016) tablosunda tutulur.
- **Bedel:** Mühür Tozu ve yang, her denemede artar: 20+10×n toz ve 100.000×(n+1) yang.

## Güvenlik

- Bütçe async okunur; ana thread'de SQL yok.
- Callback'te eşya yeniden doğrulanır: kimlik, sahiplik, hücre, efsun türü ve değeri, kilit, ticaret durumu. Arada eşya taşındıysa, satıldıysa veya değiştiyse hiçbir şey alınmaz.
- Karakter başına aynı anda tek istek işlenir (pending bayrağı); sequence koruması var.
- **Sıra:** önce bedel, sonra atış, sonra bütçe satırı. Bütçe satırı `LEAST(used+1, 10)` ile tavanda kalır; tablo CHECK kısıtı da 10'u aşmayı reddeder.
- **Log:** `ItemLog` `ATTR_REFINE` (satır, tür, eski ve yeni değer, atılan değer).
- **İstemci:** **P** tuşu pencereyi açar.

## Henüz yok

- Isıl İşlem 0–10 ve T1–T7.
- Bütçenin kademeye bağlanması.
- Tarif kartında eksik malzeme ve kaynak bağlantısı.

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/craft_route/attr_tests.cpp`: hiç düşmeme kuralı, artan bedel, paket | ✅ |
| `tools/ci/check_attr_refine.py` (016, izole MariaDB 13 tam zincir): tavanlı artış ve CHECK kısıtı | ✅ |
| MSVC game, flag açık ve kapalı | ✅ |

## Açık canlı testler

- [ ] Önizlemedeki aralık, tooltip ile tutarlı olmalı.
- [ ] Düşük sonuçta değer değişmemeli; yüksek sonuçta tooltip güncellenmeli.
- [ ] 10. denemeden sonra bütçe bitmeli; relog sonrası da bitmiş olmalı.
- [ ] İnceltme sırasında eşyayı taşı veya ticarete koy: işlem reddedilmeli, bedel alınmamalı.
