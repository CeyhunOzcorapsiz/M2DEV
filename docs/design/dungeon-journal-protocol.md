# Zindan rehberi protokolü

Tek wire kaynağı: `m2dev-server-src/src/common/dungeon_journal.h`.
Sunucu flag'i `common/service.h`, istemci flag'i `Locale_inc.h` içinde
`ENABLE_DUNGEON_INFO`; Python'a `app.ENABLE_DUNGEON_INFO` aktarılır.
Görsel flag `ENABLE_MODERN_UI` ayrıdır.

| Paket | Header | Sabit boyut | İçerik |
|---|---|---|---|
| CGRequest | `0x0A70` | 10 | uint16 header/total length; uint8 operation/index; uint32 sequence |
| GCResult | `0x0A71` | 1451 | frame; uint8 operation/status; uint32 sequence; uint8 count; 16 Row |
| Row | — | 90 | index, min/max level, party, ticket/count, cooldown/remaining, boss, state, 65-byte NUL name |

Operation: 0 liste (index 0), 1 geçiş (index 1–255; sunucu katalog ID'si tekrar
doğrulanır). Sequence sıfır olamaz. İstemci aktif isteğin operation/sequence
eşleşmesi dışındaki cevapları yok sayar; kapatma pending isteği iptal eder.

State/status: 0 hazır/başarı, 1 seviye, 2 bekleme, 3 parti, 4 bilet, 5 işlem engeli,
6 harita kullanılamıyor, 7 hızlı istek, 8 geçersiz seçim. Satır state'i 0–6'dır.
Solo/party enum'u: 0 ikisi de, 1 yalnız solo, 2 yalnız parti. Liste ve geçiş ayrı
500 ms hız sınırları kullanır; normal liste→geçiş akışı birbirini engellemez.

Alıcı sabit toplam boyut, opcode/status/count, benzersiz pozitif ID, min≤max,
party enum ve isim NUL sınırını doğrular. İsimler UTF-8 replace ile decode edilir;
kontrolsüz buffer okuması yapılmaz. Fazlar veya platformlar arasında `long` wire
alanı yoktur. C++ static_assert ve Release testleri gerçek boyutları doğrular.

UI cevabı en çok 30 saniye güncel kabul eder; cooldown sıfıra indiğinde yeni
sunucu cevabı olmadan hazır duruma geçmez. Süre yerel monotonic elapsed ile
gösterilir. 10 saniyede cevap yoksa geçiş kapalı kalır ve Yenile sunulur.

## Uyumluluk ve deployment

Önce yeni sunucu, sonra yeni istemci exe ve root paketleri dağıtılır. Yeni sunucu
eski istemciler için mevcut `/dungeon_info` komutunu ve `DungeonInfo` cevabını
korur; yeni modern UI bu yolu kullanmaz. Modern UI kapalıyken facade legacy UI'ı
açar. Protokol desteği olmayan modern istemci chat fallback yapmaz; geçiş kapalıdır.
Yeni istemci protokol flag'i açıkken eski sunucuya gönderilmez.

Rehber bu teslimde salt okunurdur. Gerçek quest/instance giriş kapılarıyla
eşdeğerlik ve kalıcılık doğrulanana kadar ham koordinat geçişi kapalıdır.
`WarpToDungeon` hem CG Travel hem legacy chat yolunda `MapUnavailable` (6)
döndürür; `WarpSet`, bilet tüketimi veya cooldown yazımı yapmaz. Hazır olabilecek
liste satırı state 6, legacy availability 0 olarak gönderilir. UI giriş kapısının
 kapalı olduğunu gösterir. Mevcut NPC/quest giriş sistemleri bu değişiklikten bağımsızdır.

Sequence yalnız yanıt korelasyonu içindir; sunucuda replay sayacı olarak tutulmaz.
500 ms oran sınırı bool seen + uint32 zaman farkıyla çalışır. Tekrarlanan Travel
 isteği kapalı geçiş fonksiyonuna gider ve ekonomik yan etki üretemez.
Giriş yeniden açılmadan önce gerçek instance oluşturma, parti lideri/boyutu,
bilet kilit/takas durumları ve bilet/cooldown kalıcılığı ayrı kritik review almalıdır.
