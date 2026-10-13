# Temel ganimet (Revizyon 10, K18)

Flag: `ENABLE_BASE_LOOT`, sunucuda varsayılan **OFF**. İstemci değişikliği gerekmez.

Karar: K18. Nihor'da otomatik toplama, crafting ile yapılan bir pet item'ı. M2DEV'de herkese açık temel özelliktir.

## Kurallar

- **Yang:** Bütün oyuncular için düşen yang doğrudan cebe gelir. Eskiden bu yalnız premium otomatik toplama veya "üçüncü el" item'ıyla oluyordu.
- **Malzeme (`ITEM_MATERIAL`) ve mühür:** Item'ın sahibi önce eski kurallarla belirlenir: tek düşüşte vuran oyuncu; çok düşüşte hasar payı ve parti sahiplik sırası. Sonra item doğrudan o sahibe verilir.
  - Malzemeler çantadaki aynı yığınlara eklenir (soketleri aynıysa, en fazla 200).
  - Mühürler önce Mühür Kasası'na, sonra çantaya gider.
- **Yere düşmeye devam edenler:**
  - Diğer item türleri (silah, zırh, iksir vb.)
  - Sahibi 30 m'den uzakta, başka haritada veya ölüyse
  - Çanta doluysa (kısmen yığılan miktarın kalanı yere düşer)
  - Hasar payı %10'un altında kalan, sahipsiz düşüşler
  - Bu durumlarda eski yerde sahiplik kuralı ve istemcideki `ENABLE_LOOT_FILTER` aynen geçerlidir.
- Battle Arena haritasında eski davranış korunur.
- İstemci normal "item alındı" bildirimini gösterir. Yaşayan Ganimet penceresi bu akışı görür.
- **Log:** `ItemLog` `BASE_LOOT` / `BASE_LOOT_STACK`.
- Rota Sözleşmeleri'nin "malzeme topla" hedefi bu yolla da ilerler.

## Henüz yok

- Malzemelerin doğrudan Malzeme Deposu'na gitmesi. Bu, depo aktarımının async DB akışı (emanet ve journal) üzerinden yapılmalı [KRİTİK]; ayrı dilim.
- Sohbette ayrı "Ganimet" sekmesi.
- K11 Toplayıcı rolünün menzil ve öncelik etkisi.

## Açık canlı testler

- [ ] Solo kesimde yang ve malzeme doğrudan gelmeli; diğer item'lar yere düşmeli.
- [ ] Partide sahiplik sırası korunmalı; uzaktaki üyeye ait malzeme yerde kalmalı.
- [ ] Dolu çantada malzeme yere düşmeli, kaybolmamalı. Kısmen dolu yığın 200'de durmalı.
- [ ] Flag kapalıyken eski davranış aynı kalmalı.
