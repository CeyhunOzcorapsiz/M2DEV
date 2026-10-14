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
- Okuma SQL hatası, eksik/geçersiz sonuç veya 0–10 dışında bütçe döndürürse işlem
  `DatabaseError` ile reddedilir; eşya, toz ve yang değişmez. Yalnız başarılı ve boş
  SELECT yeni eşyanın sıfır kullanımı sayılır.
- Callback hem descriptor handle hem karakter VID/CRC ile aynı oturuma bağlanır.
  Önceki login/karakterden kalan sonuç yeni karakterin pending durumunu değiştirmez.
- Callback'te eşya yeniden doğrulanır: kimlik, sahiplik, hücre, efsun türü ve değeri, kilit, ticaret durumu. Arada eşya taşındıysa, satıldıysa veya değiştiyse hiçbir şey alınmaz.
- Karakter başına aynı anda tek istek işlenir (pending bayrağı); sequence koruması var.
- **Sıra:** önce bedel, sonra atış, sonra bütçe satırı. Bütçe satırı `LEAST(used+1, 10)` ile tavanda kalır; tablo CHECK kısıtı da 10'u aşmayı reddeder.
  **Açık engel:** Bu sıra atomik DB transaction değildir. Yazma hatası/çökme sonrasında
  bedel, eşya ve bütçenin birlikte kalıcılaşması henüz garanti edilmez. Bu dilim yalnız
  okuma hatası ve eski oturum callback'ini kapatır; tam atomik işlem ayrı [KRİTİK] PR ister.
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
| Üretim `AttrRefineRequest`/callback harness: SQL hata/null/bozuk satır, boş SELECT, bitmiş bütçe, yeni oturum ve değişmiş eşya | ✅ Yerel MSVC |
| Üretim `RecvAttrRefine` formatı + CPython `Py_BuildValue` + gerçek UI `Receive`: 11 alan, toz ve yang | ✅ Yerel Python |
| `tools/ci/check_attr_refine.py` (016, izole MariaDB 13 tam zincir): tavanlı artış ve CHECK kısıtı | ✅ |
| MSVC game, flag açık ve kapalı | ✅ |

## Açık canlı testler

- [ ] Önizlemedeki aralık, tooltip ile tutarlı olmalı.
- [ ] Düşük sonuçta değer değişmemeli; yüksek sonuçta tooltip güncellenmeli.
- [ ] 10. denemeden sonra bütçe bitmeli; relog sonrası da bitmiş olmalı.
- [ ] İnceltme sırasında eşyayı taşı veya ticarete koy: işlem reddedilmeli, bedel alınmamalı.
- [ ] SQL okumasını boz: hata gösterilmeli, bedel/efsun/bütçe değişmemeli; DB düzeldikten sonra tekrar dene.
- [ ] Önizlemede toz ve yang birlikte görünmeli; native köprü 11 alan taşımalı.

## 14 Ekim — G-01 ilk güvenlik dilimi

İstemci köprüsünün 10 elemanlı tuple üretip 11 parametreli UI alıcısını çağırması
düzeltildi. Paket boyutları değişmedi; mevcut status numaraları korundu ve sona
`DatabaseError` eklendi. Eski Python UI bu durum için genel hata metnine düşer;
güncel sunucu/istemci/root paketi birlikte dağıtılmalı. Yeni migration yok.
Yeni native istemci derlemesi ve gerçek oyun/SQL kopma testleri bu dilimin yerel
harness sonuçlarıyla yapılmış sayılmaz. Faz 7 tamamlanmadı; atomik kayıt halen açık.
