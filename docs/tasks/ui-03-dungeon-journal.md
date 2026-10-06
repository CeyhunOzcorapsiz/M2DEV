# UI-03 — Sunucu verili zindan ve boss rehberi

Branch: `codex/ui-03-dungeon-journal`. Bağımlılık: UI-02 PR #5.
Mevcut 10 zindanın rehberi modernize edilir; FAZ 9 yeni zindan içerikleri ve
ödül sandıkları bu PR'ın kapsamına girmez. Claude review kullanıcı talebiyle beklemede.

## Kabul kriterleri

- [x] Zindan/boss sekmesi, Türkçe arama, hazır/kilitli filtre ve 10 satırlık sayfalama.
- [x] İsim, seviye, parti, bilet/adet, cooldown ve boss vnum sunucudan gelir.
- [x] Boss adı mevcut istemci mob verisinden; bilet resmi/tooltip mevcut item verisinden gelir.
- [x] Veri gelmeden, hata/zaman aşımında, eski cevapta ve cooldown bitişinde otomatik hazır gösterilmez.
- [x] Liste ve geçiş yeni CG/GC paketlerinden; yeni modern UI chat command göndermez.
- [x] Seviye/parti/bilet/cooldown/durum/harita/warp sunucuda tekrar doğrulanır.
- [x] Başarısız WarpSet bilet tüketmez veya cooldown başlatmaz; yinelenen geçiş pending warp ile engellenir.
- [x] Paket boyutu, enum, ID, string uzunluğu, satır sayısı ve cevap korelasyonu kontrol edilir.
- [x] Yerel game/db ve istemci MSVC Release derlemesi; C++ ve Python regresyonları.
- [ ] Canlı oyun bilet/cooldown/parti/ışınlanma ve kalıcılık testleri.
- [ ] Linux derleme, native flag kapalı derleme ve yerel review.

## Elle test listesi

- [ ] Önce sunucu, sonra istemci exe/root paketleri; `uidungeoninfo_legacy.py` dahil iki UI modülü.
- [ ] F9, iki sekme, Türkçe/ASCII arama, hazır/kilitli/sonuçsuz filtre, sayfalama ve ESC.
- [ ] Sunucu listesiyle seviye/parti/bilet/adet/boss/cooldown bilgilerini karşılaştır.
- [ ] Seviye düşük/yüksek, eksik bilet, parti gerekli/solo gerekli ve bekleyen zindan.
- [ ] Ölü/stun/observer, depo/ticaret/mağaza/cube ve portal bekleme durumları.
- [ ] Geçerli/geçersiz harita; başarısız warp sonrası bilet ve cooldown değişmemesi.
- [ ] Tekrar/duble geçiş; biletin bir kez tüketilmesi; relog/kanal/sunucu restart kalıcılığı.
- [ ] Bilet tooltip'i; boss mob adı; 1024×768, 1280×720, 1920×1080, RTL ve uzun isimler.
- [ ] Kısmi/yanlış uzunluk, opcode/ID, eksik NUL, aşırı/tekrarlı satır ve eski sequence.
- [ ] Boş liste, timeout, gönderme hatası; kapat/yeniden aç ve gecikmiş cevap.
- [ ] Modern UI kapalı legacy F9 ve komut cevabı; protokol kapalı modern görünümde geçiş engeli.
- [ ] `_start_server.bat`, syserr, giriş noktaları ile gerçek zindan quest koşullarının karşılaştırılması.

## Doğrulama — 2026-10-07

- MSVC x64 game+db Release, `m2dev-server-src/build/ui03-server`; log
  `m2dev-server-src/build/ui03-server-build.log`, exit 0.
- MSVC istemci Release UserInterface; log `m2dev-client-src/build/ui-03-build.log`, exit 0.
  Vendor Python zlib PDB LNK4099 uyarıları mevcut.
- `tools/tests/ui03` Release CTest: paket ve gerçek ortak giriş politikası kontrolü geçti.
- `tools/ui/check_dungeon_ui.py`: gerçek UI/game/interface callback'leri, native pencere
  stub'ı ve Tahoma ölçümüyle korelasyon, boş/hata, filtre/sayfa/boss, süre, geçiş
  engeli, UI sınırları ve legacy flag modu geçti.
- UI-00/UI-01/UI-02 Python regresyonları tekrar geçti.
- Linux ortamı yok (WSL kurulu değil); Linux derleme, native C++ flag kapalı derleme,
  gerçek sunucu açılışı, migration ve canlı oyun testleri yapılmadı.

Migration/SQL yok; ana thread'e SQL eklenmez. Sunucudaki bilet tüketimi ve cooldown
mekaniği korunur; ücret veya yeni ödül tanımlanmaz. Gerçek instance/quest kapıları
FAZ 9'da ayrıca doğrulanır. Boss rehberi kesim geçmişi tutmaz; sunucu ödül listesi
sağlamadığı için bunu açıkça gösterir. Bu faz tam oyun içeriği veya review tamamlandı
anlamına gelmez. Protokol/deploy: `docs/design/dungeon-journal-protocol.md`.
