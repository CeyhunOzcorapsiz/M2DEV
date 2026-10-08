# Claude review takip kaydı — 8 Ekim

PR #1 kullanıcı tarafından merge edildi; Codex merge yapmadı. #2 güncel kaynak
`43e66407` üzerindeki incelemeyi takip eder. #3–#9 UI ve #10 mühür zinciri
phase-1'in güncel ucuna sırayla rebase edilecektir; her eski uç ayrıca saklanır.

## Uygulanan küçük notlar

- CI ve Claude Review pull_request hedefleri main ve codex/** oldu. CI yalnız
  Ubuntu game/db ve MariaDB'dir; istemci/quest eklenmedi.
- Claude Review kullanıcı isteğiyle GitHub'da yeniden active. PR sayısı prompt'ta
  doğrudan, SHA checkout ve aynı-repo/fork koruması, OAuth secret adı korunur.
- COPYING.LIB lisansı LFS dışında düz metindir. syslog header ignore istisnası
  zaten mevcuttu; korundu.
- Logger kapalı stream'i backoff ile yeniden açar; mevcut gün arşivi korunur,
  remove başarısız fakat copy tamamlandıysa yeni active log truncate edilir.
  Suffix'li arşivler retention kapsamındadır. Gerçek reopen/locked-file hata
  enjeksiyonu tam canlı kabulü değildir; ayrı review'da kontrol edilir.
- Baseline migration import yalnız loopback kabul eder; check-only DB'ye erişmez.
- Eski merge/review bekleme notları güncellendi. Desktop main'deki kullanıcının
  commit edilmemiş çalışma/deploy kopyaları silinmez veya commit edilmez.

## Bekleyen kapsam

Offline shop mutasyonları DirectQuery/legacy yoldadır. Worker/persistence fence
ve crash/dupe kabulü FAZ 1'in açık işleridir; bu review takibi tamamlandı saymaz.
PR #10 katalog temeli ve kapalı ENABLE_EMBLEM_V2 flag'i korunur; combat/equip
ve DPS/persistence uygulanmış sayılmaz. Güncel rebase uçları, testler ve gerçek
oyun/açılış sınırları aşağıda teslim sırasında kaydedilecektir.
