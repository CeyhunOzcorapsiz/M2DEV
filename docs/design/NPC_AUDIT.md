# NPC denetimi (K30)

`python tools/content/npc_audit.py` ile üretilir; elle düzenlenmez. Satır satır liste: `NPC_CATALOG.csv`.
Öneri sütunu, merkez şehir ve bölgeler kurulurken elle uygulanır.

## Özet (68 etkin harita)

| Öneri | NPC türü | Spawn |
|---|---:|---:|
| hub | 36 | 117 |
| gate | 1 | 31 |
| zone | 65 | 158 |
| remove | 19 | 41 |
| **toplam** | **121** | **347** |

## Şehre taşınacak hizmetler (hub)

| vnum | Ad | Mağaza / hizmet | Spawn |
|---:|---|---|---:|
| 9001 | Silah Satıcısı | Weapon Shop Dealer | 7 |
| 9002 | Zırh Satıcısı | Armour Shop Dealer | 7 |
| 9003 | Satıcı | General Store Saleswoman | 10 |
| 9005 | Depocu | gold_bar_shop | 10 |
| 9009 | Balıkçı | Fisherman | 26 |
| 20001 | Simyacı | Alchemist | 4 |
| 20015 | Deokbae | pick_shop | 3 |
| 20016 | Demirci | blacksmith | 10 |
| 20018 | Baek-Go | cube | 3 |
| 20042 | Seyyar satıcı | Peddler | 3 |
| 20084 | Biyolog Chaegirab | biologist | 3 |
| 20300 | Bedensel Savaş Öğretmeni | skill_teacher | 1 |
| 20301 | Zihinsel Savaş Öğretmeni | skill_teacher | 1 |
| 20302 | Yakın Dövüş Öğretmeni | skill_teacher | 1 |
| 20303 | Uzak Dövüş Öğretmeni | skill_teacher | 1 |
| 20304 | Büyülü Silah Öğretmeni | skill_teacher | 1 |
| 20305 | Kara Büyü Öğretmeni | skill_teacher | 1 |
| 20306 | Ejderha Gücü Öğretmeni | skill_teacher | 1 |
| 20307 | İyileştirme Öğretmeni | skill_teacher | 1 |
| 20320 | Bedensel Savaş Öğretmeni | skill_teacher | 1 |
| 20321 | Zihinsel Savaş Öğretmeni | skill_teacher | 1 |
| 20322 | Yakın Dövüş Öğretmeni | skill_teacher | 1 |
| 20323 | Uzak Dövüş Öğretmeni | skill_teacher | 1 |
| 20324 | Büyülü Silah Öğretmeni | skill_teacher | 1 |
| 20325 | Kara Büyü Öğretmeni | skill_teacher | 1 |
| 20326 | Ejderha Gücü Öğretmeni | skill_teacher | 1 |
| 20327 | İyileştirme Öğretmeni | skill_teacher | 1 |
| 20340 | Bedensel Savaş Öğretmeni | skill_teacher | 1 |
| 20341 | Zihinsel Savaş Öğretmeni | skill_teacher | 1 |
| 20342 | Yakın Dövüş Öğretmeni | skill_teacher | 1 |
| 20343 | Uzak Dövüş Öğretmeni | skill_teacher | 1 |
| 20344 | Büyülü Silah Öğretmeni | skill_teacher | 1 |
| 20345 | Kara Büyü Öğretmeni | skill_teacher | 1 |
| 20346 | Ejderha Gücü Öğretmeni | skill_teacher | 1 |
| 20347 | İyileştirme Öğretmeni | skill_teacher | 1 |
| 20349 | Seyis | Stable Boy | 7 |

## Kaldırılacaklar (remove)

| vnum | Ad | Spawn | Haritalar |
|---:|---|---:|---|
| 9011 | Evlenme Tasarımcısı | 1 | metin2_map_wedding_01:1 |
| 20004 | Dilenci | 1 | Metin2_map_CapeDragonHead:1 |
| 20096 | ??? ??? | 1 | metin2_map_trent02:1 |
| 20351 | Salon Bekçisi | 10 | metin2_map_wedding_01:10 |
| 20352 | Hasun Taş Anıtı | 4 | metin2_map_monkey_dungeon:1; metin2_map_monkey_dungeon_11:1; metin2_map_monkey_d |
| 20353 | Seul Rong Taş Anıtı | 1 | map_n_threeway:1 |
| 20365 | To Anıtı | 1 | metin2_map_spiderdungeon:1 |
| 20369 | Lee Chung | 1 | metin2_map_milgyo:1 |
| 20370 | Zehirlenen Asker | 1 | metin2_map_milgyo:1 |
| 20374 | Bekçi | 2 | metin2_map_BayBlackSand:1; metin2_map_dawnmistwood:1 |
| 20375 | Ahşap Barikat | 8 | map_n_snowm_01:2; metin2_map_BayBlackSand:2; metin2_map_dawnmistwood:2; metin2_m |
| 20377 | Saray Bekçisi | 1 | Metin2_map_CapeDragonHead:1 |
| 20379 | Yaralı Asker | 2 | metin2_map_BayBlackSand:1; metin2_map_n_snow_dungeon_01:1 |
| 20380 | Yon-I Gezgini | 1 | Metin2_map_CapeDragonHead:1 |
| 20381 | Konfüçyus | 1 | Metin2_map_CapeDragonHead:1 |
| 20382 | Kaya Çiçeği | 1 | Metin2_map_CapeDragonHead:1 |
| 20385 | Am-heh Gorge | 1 | metin2_map_n_flame_dungeon_01:1 |
| 20392 | Ölü Asker | 1 | map_n_snowm_01:1 |
| 20393 | Yaralı Asker | 2 | map_n_snowm_01:1; metin2_map_n_flame_dungeon_01:1 |

## Başlangıç haritaları

| Harita | NPC spawn | hub | gate | zone | remove |
|---|---:|---:|---:|---:|---:|
| metin2_map_a1 | 48 | 27 | 1 | 20 | 0 |
| metin2_map_b1 | 45 | 24 | 1 | 20 | 0 |
| metin2_map_c1 | 46 | 25 | 1 | 20 | 0 |
