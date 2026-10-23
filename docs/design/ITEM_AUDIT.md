# Eşya denetimi (K31)

`python tools/content/item_audit.py` ile üretilir; elle düzenlenmez. Satır satır liste: `ITEM_CATALOG.csv`.
Karar sütunu öneridir; yeni vnum dünyasına geçerken uygulanır (K31).

## Özet

| Karar | Eşya |
|---|---:|
| keep | 138 |
| reuse | 3519 |
| review | 1619 |
| retire | 772 |
| **toplam** | **6048** |

## Sınıflar

| Sınıf | Karar | Eşya |
|---|---|---:|
| gear | reuse | 3519 |
| consumable | review | 820 |
| chest | review | 279 |
| other | review | 230 |
| quest_or_book | review | 222 |
| placeholder | retire | 190 |
| competitor_import | retire | 178 |
| dragon_soul | retire | 151 |
| seal | keep | 126 |
| retired_policy | retire | 118 |
| event | retire | 106 |
| mall_unique | review | 68 |
| mall_unique | retire | 29 |
| rune | keep | 12 |

## Kaynaksız eşyalar

Hiçbir mağaza, düşme, sandık, küp, balıkçılık, görev veya arıtma zincirinde geçmeyen ve emekliye ayrılmamış: **1195**.
Bunlar oyunda elde edilemez; yeni dünyada ya bir kaynağa bağlanır ya da emekliye ayrılır.

## Rakipten aktarılanlar

`tools/import_celestial_items.py` ilk commit'te bir rakibin item_proto'sundan 178 satır kopyalamıştı; hepsi `retire`.

## Türe göre

| Tür | keep | reuse | review | retire |
|---|---:|---:|---:|---:|
| ITEM_ARMOR | 0 | 1507 | 0 | 20 |
| ITEM_BELT | 0 | 90 | 0 | 0 |
| ITEM_BLEND | 0 | 0 | 8 | 0 |
| ITEM_CAMPFIRE | 0 | 0 | 1 | 0 |
| ITEM_CONTAINER | 0 | 0 | 1 | 0 |
| ITEM_COSTUME | 0 | 544 | 0 | 105 |
| ITEM_DS | 0 | 0 | 0 | 150 |
| ITEM_ELK | 0 | 0 | 1 | 0 |
| ITEM_EMBLEM | 131 | 0 | 0 | 0 |
| ITEM_EXTRACT | 0 | 0 | 0 | 2 |
| ITEM_FISH | 0 | 0 | 42 | 0 |
| ITEM_GIFTBOX | 0 | 0 | 271 | 13 |
| ITEM_LOTTERY | 0 | 0 | 1 | 0 |
| ITEM_MATERIAL | 6 | 0 | 425 | 7 |
| ITEM_METIN | 0 | 0 | 123 | 0 |
| ITEM_NONE | 0 | 0 | 0 | 317 |
| ITEM_PICK | 0 | 0 | 10 | 0 |
| ITEM_POLYMORPH | 0 | 0 | 6 | 0 |
| ITEM_QUEST | 0 | 0 | 176 | 73 |
| ITEM_RESOURCE | 0 | 0 | 15 | 0 |
| ITEM_ROD | 0 | 0 | 20 | 0 |
| ITEM_SKILLBOOK | 0 | 0 | 45 | 0 |
| ITEM_SKILLFORGET | 0 | 0 | 1 | 0 |
| ITEM_SPECIAL | 0 | 0 | 67 | 4 |
| ITEM_TREASURE_BOX | 0 | 0 | 4 | 0 |
| ITEM_TREASURE_KEY | 0 | 0 | 4 | 0 |
| ITEM_UNIQUE | 0 | 0 | 68 | 48 |
| ITEM_USE | 1 | 0 | 330 | 8 |
| ITEM_WEAPON | 0 | 1378 | 0 | 25 |
