# UI-03 — Sunucu verili zindan ve boss rehberi

Branch: `codex/ui-03-dungeon-journal`. UI-02 PR #5 merge edildi; PR #6 doğrudan main tabanlıdır ve kritik review bekler.

Mevcut 10 zindanın rehberi modernize edilir. Bu teslim salt okunurdur: gerçek quest/instance kapılarıyla eşdeğerlik doğrulanana kadar rehberden doğrudan geçiş sunucuda kapalıdır. Yeni zindan/ödül/instance sistemi içerik fazının kapsamıdır.

## Kabul kriterleri

- [x] Zindan/boss sekmesi, Türkçe arama, hazır/kilitli filtre ve sayfalama.
- [x] İsim, seviye, parti, bilet/adet, cooldown ve boss vnum sunucudan gelir.
- [x] Boss adı/bilet resmi ve tooltip mevcut istemci verisinden gelir.
- [x] Veri gelmeden, hata/zaman aşımında, eski cevapta veya cooldown bitişinde geçiş açılmaz.
- [x] Modern UI tipli CG/GC kullanır; paket boyutu, enum, ID, NUL, satır sayısı ve cevap korelasyonu kontrol edilir.
- [x] Gerçek giriş kapıları doğrulanmadan CG Travel ve legacy chat WarpToDungeon yolları sunucuda reddedilir; bilet/cooldown/konum değişmez.
- [x] Sunucu kapalı satır gönderir; modern ve legacy UI geçiş butonunu kapalı gösterir.
- [x] Kullanılmayan sunucu sequence saklama kaldırıldı; sequence yanıt korelasyonudur, 500 ms oran sınırı korunur.
- [x] Native paket ve gerçek üretim geçiş fonksiyonu testleri 2/2 geçti.
- [x] Python zindan/HUD kontrolleri ve yerel MSVC game/db derlemesi geçti.
- [ ] Güncel istemci MSVC derlemesi ve Linux/MariaDB CI sonucu doğrulandı.
- [ ] Native ENABLE_DUNGEON_INFO kapalı derleme.
- [ ] Canlı oyun kabulü ve Claude kritik faz sonu review.

## Elle test listesi

- [ ] Önce sunucu, sonra istemci exe/root; uidungeoninfo_legacy.py dahil iki UI modülü.
- [ ] F9, zindan/boss sekmeleri, Türkçe/ASCII arama, filtre, sayfa ve ESC.
- [ ] Sunucu listesindeki seviye/parti/bilet/boss/cooldown verisini karşılaştır.
- [ ] Koşulları sağlayan karakterde modern giriş kapısı kapalı ve geçiş butonu disabled.
- [ ] Modern flag kapalı legacy UI: veri gelmeden ve availability 0 geldiğinde geçiş kapalı.
- [ ] Elle CG Travel veya /dungeon_info warp gönderildiğinde konum, bilet ve cooldown değişmez.
- [ ] Ölü/stun/observer, depo/ticaret/mağaza/cube; relog/kanal/restart sonrası rehber.
- [ ] 1024×768, 1280×720, 1920×1080, RTL, uzun isim ve bilet tooltip'i.
- [ ] Yanlış uzunluk/opcode/ID, eksik NUL, aşırı/tekrarlı satır, eski cevap sequence.
- [ ] Boş liste, timeout, gönderme hatası ve kapat/yeniden açta gecikmiş cevap.
- [ ] _start_server.bat, syserr ve mevcut NPC/quest girişlerinin normal çalışması.

## Kanıt — 12 Ekim main geçişi

- #5 merge sonrası yalnız UI-03 güncel main `43ec2d7d` üzerine taşındı.
- Claude #6060101599 bulgu 1/2: ham koordinat geçişi ve bilet/cooldown yazımı kaldırıldı. Yeniden açılması authoritative instance ve kalıcılık uygulamasının kritik review'ına bağlıdır.
- Bulgu 3: m_dungeonJournalSequence yerine yalnız oran sınırını başlatan bool seen tutulur; replay önleme iddiası yoktur.
- Bulgu 4: legacy warp aynı kapalı fonksiyondan geçer; liste komutu geriye uyumluluk için korunur.
- tools/tests/ui03: CG/GC sınırları ve üretim WarpToDungeon için null/non-PC/disconnected/invalid ID/100 tekrar; yan etki sayaçları sıfır, 2/2 CTest başarılı.
- check_dungeon_ui.py: gerçek UI/callback kodu native pencere stub'ıyla; kapalı modern/legacy satır, korelasyon, timeout, cooldown, arama/sayfa ve UI sınırları geçti.
- check_hud_ui.py geçti. Bunlar canlı render kanıtı değildir.
- MSVC game/db Release: exit 0; m2dev-server-src/build/ui03-main-server.log.

SQL/migration yok. Wire boyutları ve enum değerleri değişmez; ortak başlık sunucu ve istemcide kullanılır. ENABLE_DUNGEON_INFO protokolü, ENABLE_MODERN_UI görünümü kontrol eder. Pack/deploy, sunucu açılışı/syserr, native flag-off ve canlı oyun testleri yapılmış sayılmaz. Faz UI-03 kod teslimi hazır olduğunda Claude faz sonu review'ı bekler; Codex merge etmez.
