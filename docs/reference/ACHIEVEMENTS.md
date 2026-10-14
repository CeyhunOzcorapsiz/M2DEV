# Başarımlar (Revizyon 10, K26)

Flag: `ENABLE_ACHIEVEMENTS`, sunucuda ve istemcide varsayılan **OFF**. İstemcide `ENABLE_MATERIAL_STORAGE` ve `ENABLE_SEAL_VAULT` gerektirir.

## Kurallar

- **Sayaçlar sunucuda tutulur:**
  - Canavar, boss ve metin kesimi
  - Zindan aşaması (K17 hedefi tamamlanınca zindandaki herkese)
  - Mühür besleme
  - Hüner damgası
  - Yükseltme denemesi
  - Biten Rota Sözleşmesi
  - Açık Hatıra sayısı
- 9 sayaçta toplam 23 başarım var; kademeler artan hedeflerle ilerler.
- **Ödüller güç vermez:** başarım puanı, Mühür Tozu, Damga Taslağı ve Hüner Mürekkebi (K21 ticari ham mallar). Ödül çantaya, çanta doluysa Posta Kutusu'na gider.
- **Kayıt:** Sayaçlar ve alınan ödül maskesi karakter quest flag'lerinde tutulur; relog ve kanal değişiminde korunur.
  - Sayaçlar `INT_MAX`'ta doyar.
  - Ödül alınırken önce bit işaretlenir, sonra ödül verilir; tekrar paket ödemez (sequence koruması).
- **Arayüz:** Rota Sözleşmeleri (K) penceresindeki **Başarımlar** düğmesi açar.
- İstemci ve sunucu tabloları CI'da karşılaştırılır (`tools/tests/achievements/parity.py`).

## Açık canlı testler

- [ ] Sayaçlar her eylemde artmalı; tamamlanınca sohbet bildirimi gelmeli.
- [ ] Ödül bir kez alınabilmeli; dolu çantada postaya gitmeli.
- [ ] Relog ve kanal değişiminden sonra sayaçlar ve alınmış ödüller korunmalı.
