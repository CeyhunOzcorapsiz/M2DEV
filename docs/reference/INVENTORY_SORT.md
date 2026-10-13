# Envanter sıralama — Revizyon 03, beşinci dilim

Ön koşul: #34 Posta Kutusu. Bu dilim Faz 3'ün son uygulama parçasıdır.

## Oyuncu akışı

Envanter kategori panelindeki **Sırala ve birleştir** düğmesi tek istek gönderir. Sunucu sırasıyla:

1. **Yığınları birleştirir:** Aynı vnum'a ve aynı socket/bonus değerlerine sahip yığınlar en öndeki yığına toplanır (en fazla 200). Boşalan yığın normal `SetCount(0)` yoluyla silinir.
2. **Düzeni planlar:** Bütün ana envanter eşyaları için düzen önceden hesaplanır. Sıra:
   - ekipman
   - malzeme/taş/kaynak
   - tüketilebilir
   - sandık/anahtar
   - diğer

   Aynı vnum yan yana gelir, büyük yığın önce gelir. Çok hücreli eşyalar sayfa sınırını aşmaz. Gruplu düzen parçalanma yüzünden sığmazsa uzun eşyalar önce yerleştirilerek ikinci deneme yapılır. O da sığmazsa **hiçbir eşyanın yeri değişmez** (yalnız birleştirme kalır).
3. **Uygular:** Yeri değişecek eşyaların hepsi önce çıkarılır, sonra yeni hücrelerine konur. Ara durumda çakışma ya da düşme olamaz.
4. **Kısayolları taşır:** Eşyaya bağlı kısayollar tüm permütasyon tek seferde uygulanarak yeni hücreye taşınır. `SetQuickslot`'un zincirleme silme davranışı bu yüzden kullanılmaz.

## Sınırlar

- **Kapsam:** Ana envanter. Kemer, ekipman, DS envanteri ve depolar sıralanmaz.
- **Çalışmadığı durumlar:**
  - ölüyken veya sersemlemişken
  - ticaret, depo, kendi pazarı, NPC dükkânı veya küp açıkken
  - quest çalışırken
  - depo/posta aktarımı beklerken (`CanHandleItem` → `IsStoragePending`)
  - kilitli veya işlemdeki bir eşya varken
- **Hız sınırı:** 2 saniyede bir. İstek sırası artan bir sequence ile korunur.
- **Gözlemci modu:** Handler `blockObs`.
- **DB/migration:** Değişiklik yok. Konum ve adet değişiklikleri mevcut item save yoluyla gider; risk sınıfı oyuncunun elle `MoveItem` ile yaptığı birleştirme/taşımayla aynıdır.

## Flag ve paket

- `ENABLE_INVENTORY_SORT` varsayılan **OFF**; sunucu ve istemcide aynı.
- CG `0x0350`, 8 B (`static_assert`). Geçersiz paket → `PHASE_CLOSE`.
- Saf yerleşim algoritması `common/inventory_sort.h` içinde. `tools/tests/inventory_sort` iki ve dört sayfa için şunları test eder:
  - gruplama
  - determinizm
  - parçalanmada ikinci deneme
  - sayfa sınırı
  - taşma reddi

## Açık canlı testler

- [ ] Karışık çanta (1–3 hücreli, kısmi yığınlar, efsunlu aynı vnum) → sıralama → relog. Konum ve adetler korunmalı.
- [ ] Kısayoldaki iksir ve kemer kısayolları sıralamadan sonra doğru eşyayı göstermeli.
- [ ] Kategori filtresi açıkken sıralama; ticaret ya da depo açıkken ret.
- [ ] Sıralama sırasında istemciyi öldürüp tekrar girmek. Eşyalar kaybolmamalı ya da çoğalmamalı.
