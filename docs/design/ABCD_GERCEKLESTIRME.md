# A–D: istemci taslaklarını gerçek sistemlere çevirme

18 Ekim 2026. Kaynak: `docs/reference/ABCD_LOCAL_REVIEW_2026-10-18.md` denetimi ve
kullanıcının "hepsini şimdi gerçek yap" kararı. Entegrasyon dalı:
`claude/abcd-entegrasyon` (15 yerel dal + #93–#99 tek dalda).

## Ortak kurallar (her sistem için kabul şartı)

1. **Sunucu otoritesi.** İstemci yalnız istek gönderir ve sunucunun gönderdiği
   durumu gösterir. Yerel JSON, yerel sayaç veya "başarılı" mesajı ilerleme,
   sahiplik ya da ödül sayılmaz.
2. **Tipli paketler.** Her sistem kendi CG/GC başlığına ve `ENABLE_*` flag'ine
   sahiptir. Sohbet komutu (`/xxx`) yalnız pencere açar; işlem yapmaz.
   Paket boyutları `static_assert` ile, istemci ve sunucu header ID'leri test ile eşlenir.
3. **Kalıcılık ve atomiklik.** Kalıcı veri yeni migration ile gelir. Ödül, koşullu
   UPDATE/INSERT ile önce DB'de "alındı" işaretlenir; etkilenen satır 1 değilse
   eşya verilmez. Dolu çantada ödül Posta Kutusu'na gider.
4. **Relog, kanal değişimi ve iki istemci** senaryoları her sistemin testinde yer alır.
5. **Ücretli içerik yok.** Premium/ücretli kademe veya güç satışı yok.
6. **Nihor kopyası yok.** İsim, sayı ve mekanik Nihor2/Celestial/Origins ile eşleşmez.

## Sistemler ve sunucu tasarımı

| Kod | Sistem | Sunucu tarafı (yeni/yeniden kullanılan) | Kalıcı veri |
|---|---|---|---|
| C4.1 | Etkinlik Takvimi | `event_schedule` tablosu; sunucu her dakika aktif satırları mevcut event flag'lerine uygular; istemciye haftalık program + aktif bonus paketi | migration: `event_schedule` |
| C4.2 | Bilgi Yarışması (OX) | Mevcut `COXEventManager`: GM/takvim başlatır; soru, süre, cevap ve elenme sunucuda; istemciye tipli soru/sayaç/sonuç paketi | sorular `oxquiz` dosyası; ödül log |
| C4.3 | Yan meslekler | Mevcut `fishing`/`mining`: sunucu hedef pencereyi (zaman) seçer, istemci basış zamanını yollar, isabeti sunucu ölçer; ustalık seviyesi DB'de | migration: `player_gathering` (tür, seviye, xp) |
| D5.3 | Sezon Yolculuğu | Mevcut `CBattlePassManager` genişler: yalnız ücretsiz yol, sezon kimliği, günlük/haftalık görev; ayrı "sezon" penceresi kaldırılır, tek pencere | migration: sezon/görev/alındı tabloları |
| D2.1 | Unvan ve rozet | Unvan kataloğu sunucuda; hak kazanma başarımlardan ve içerikten; seçili unvan isim paketinde diğer oyunculara yayılır | migration: `player_title` |
| D2.3 | Parti ganimet kuralları | `CParty` dağıtım modu (serbest / sırayla / rastgele); yer eşyası sahipliği sunucuda moda göre atanır; değişikliği yalnız lider yapar | yok (parti ömrü) |
| D2.2 | Grup Bulucu | Çekirdekler arası (P2P) ilan listesi; ilan oluştur/kaldır/başvur; lider onayıyla davet; süre dolumu | yok (bellek, TTL) |
| D5.1 | Gardırop / görünüm | Hesap geneli görünüm koleksiyonu; görünüm uygulama ekipmanın `socket` alanında görünüm vnum'u; güç vermez; manken önizleme yalnız istemcide | migration: `account_appearance` |
| C3 | Kristal Savunması | Mevcut K17 zindan motoru (dungeon flow) üstünde dalga aşamaları: spawn, kristal HP'si, kazanma/kaybetme, tek ödül | ödül log |
| C2 | Kadim Geçitler | Anahtar eşya ile instance; kademe ve mutatörler sunucuda uygulanır (mob HP/hasar/hız, ödül çarpanı); haftalık mutatör sunucu saatine bağlı | migration: `player_portal_progress` |

## İstemci taslaklarında düzeltilecekler (gerçek sistem öncesi)

- **Kısayollar:** F10 Savaş Bileti (main'deki gerçek sistem) korunur. Takvim,
  OX, gardırop ve geçitler Sistem Merkezi'nden açılır; çakışan tuş eklenmez.
- **Sohbet komutları:** `uichat.py` içindeki tekrarlı `if/elif` zinciri tek
  komut tablosuna iner.
- **A4:** "43 pencere modernleşti" iddiası doğrulanmadı; ortak tema dönüştürücüsü
  vardır, pencere pencere kontrol listesi oyun içi testte doldurulur.
- **B2:** "Otomatik" atmosfer modu sürekli gündüz seçiyor; sunucu saatine bağlı
  gün/gece döngüsü yapılmalı. **B4:** telegraph çizicisinin sunucu boss
  saldırısına bağlanması gerekli. **B6:** merkez şehir yalnız tasarım dokümanıdır.

## Sıra

1. Entegrasyon dalının derlenmesi, sunucu açılışı ve istemci girişinin testi.
2. Küçükten büyüğe: C4.1 → C4.2 → C4.3 → D5.3 → D2.1 → D2.3 → D2.2 → D5.1 → C3 → C2.
3. Her sistem ayrı commit grubu, kendi testleri ve `docs/TEST_GUIDE.md` adımları ile.
