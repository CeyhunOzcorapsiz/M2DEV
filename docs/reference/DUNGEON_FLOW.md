# K17 kısa zindan akışı (Revizyon 08, 2. dilim): motor

Flag: `ENABLE_DUNGEON_FLOW`, sunucuda ve istemcide varsayılan **OFF**.

Karar: K17. Zindanlar kısa, hızlı ve tekrar oynanır olmalı. Anahtar, sütun ve kapı avı yok. Aşama hedefi HUD'da görünür ve hedef dolunca **1,5 sn sonra otomatik geçiş** olur.

Bu dilim yalnız **motoru** getirir: aşama hedefi, sayaç, HUD ve otomatik geçiş olayı. Zindanlar bu API ile tek tek yeniden yazılır (içerik işi, sonraki dilimler).

## Quest API

```lua
-- stage, kind (1 canavar, 2 metin, 3 boss), hedef sayı, 1,5 sn sonra tetiklenecek server timer adı, isteğe bağlı süre sınırı (sn)
d.set_goal(1, 1, 30, "k17_farm_stage_clear", 180)
d.clear_goal()
d.get_goal_progress()

when k17_farm_stage_clear.server_timer begin
    -- argüman zindan harita indeksidir; sıradaki aşamayı kur
    d.set_regen_file(...)
    d.set_goal(2, 3, 1, "k17_farm_boss_clear", 180)
end
```

- **Sayım sunucuda:** Zindandaki her kesim, hedefin türüne göre sayılır. Metin taşı ve boss (`MOB_RANK_BOSS` ve üstü) normal canavar sayılmaz.
- **Tek tetik:** Hedef dolduğunda zamanlayıcı **bir kez** kurulur; sonraki kesimler yeniden tetiklemez (birim testli).
- **HUD:** Her sayaç değişiminde zindandaki bütün oyunculara GC `0x03A0` (15 B) gönderilir: aşama, tür, ilerleme, hedef, geçen süre, süre sınırı, temizlendi. Sonradan giren veya yeniden bağlanan oyuncu mevcut aşamayı hemen görür.
- **İstemci:** Ekranın üstünde "Aşama 1 · Canavar 12/30 · Süre 01:23 / 03:00" görünür. Temizlenince "Sıradaki aşama birazdan başlıyor" yazar.

## Zorluk kademeleri (K25)

`d.set_difficulty(1|2|3)` ve `d.get_difficulty()`.

| Kademe | Canavarın verdiği hasar | Canavarın aldığı hasar (etkin HP) |
|---|---|---|
| 1 Normal | ×1 | ×1 |
| 2 Usta | ×1,5 | ×0,4 (≈2,5 kat HP) |
| 3 Efsane | ×2,5 | ×1/6 (6 kat HP) |

- Proto'daki max HP değişmez. Ölçekleme `CHARACTER::Damage` içinde, PvE-only kontrolünden sonra yapılır; PvP yolu yok.
- Ödül çarpanı yoktur (K17: mutatörler yalnız malzeme ve EXP verir).
- Usta veya Efsane zindanda bir boss ailesi kesilince Hatıra o kademeye yükselir (K22). Kademe hiçbir zaman düşmez.

## İlk uygulama: Maymun Zindanı

`xxx_monkey_dungeon.quest`, girişte `d.set_goal(1, 3, 1, "monkey_dungeon_k17_clear", 1200)` çağırır:

- Hedef: boss. Süre sınırı mevcut 20 dakika kuralı.
- Boss kesilince 1,5 sn sonra zindana duyuru gider; mevcut 30 sn çıkış akışı aynen kalır.
- Flag kapalıyken `d.set_goal` tanımsız (`nil`) olduğundan quest eskisi gibi çalışır.
- Yeni fonksiyonlar `quest_functions` listesine eklendi; quest `qc.exe` ile derlendi.

## Zorluk seçimi ve boss HUD'u (K25)

`dungeon_difficulty.quest`, giriş NPC'lerine (20394 Alev, 20395 Kar, 20367 Şeytan Katakombu, 20348 Şeytan Kulesi, 20350 Maymun) "Zindan zorlugu" seçeneği ekler:

- Seçim Normal / Usta / Efsane'dir ve `pc` quest flag'inde 15 dakika saklanır. Grupta yalnız lider seçebilir.
- Seçim, lider (ya da tek oyuncu) desteklenen bir zindan örneğine girdiğinde bir kez `d.set_difficulty` ile uygulanır.
- `d.setf("k25_set")` sayesinde bir koşu sırasında zorluk değişmez. Desteklenen haritalar: 351, 352, 216, 66, 107–109.
- Boss aşamasında HUD:

| Zindan | Aşama | Hedef | Süre |
|---|---|---|---|
| Alev | 17 | boss | 10 dk |
| Kar | 10 | boss | 10 dk |
| Şeytan Katakombu | 6 (Büyük Kral), 7 (İmparator) | boss | 10 dk |
| Şeytan Kulesi | 9 | boss | 15 dk |

- `xxx_monkey_dungeon.quest` `locale_list`'te yoktu; bu yüzden Maymun HUD'u hiç derlenmiyordu. Listeye eklendi ve metni Türkçeleştirildi.

## Henüz yok

- Ara aşamaların K17'ye göre yeniden yazılması (şimdilik yalnız boss aşaması HUD'da): Normal 1–3 dk, Usta 3–5, Efsane 6–10.
- "Bekle" partisi oylaması ve ayar menüsünden kapatma.
- Tek ödül ekranı ve "Tekrar gir"; bilet ve bekleme süresinin sunucuda doğrulanması.
- Saatlik verim bütçesi.
- Saat Yemini'nin bu zamanlayıcıya bağlanması.

## Test

| Kontrol | Sonuç |
|---|---|
| `tools/tests/dungeon_flow`: tür eşleşmesi, tek tamamlanma, yeniden tetiklenmeme, hedef sınırları, HUD boyutu | ✅ |
| MSVC game, flag açık ve kapalı | ✅ |
