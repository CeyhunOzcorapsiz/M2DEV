# Codex geliştirme ve Claude review

Codex her fazı `codex/<faz>-<görev>` branch'inde geliştirir ve ayrı PR açar.
Claude derleme, migration, açılış ve satır satır inceleme sonucunu güncel head SHA
ile PR'a yorum olarak yazar. Merge kararı kullanıcıdadır; Codex PR merge etmez.

## İlk kurulum

1. Bu altyapı PR'ını Claude'a ilet; yerel review ortamını kurmasını iste.
2. GitHub repository Actions secret adı `CLAUDE_CODE_OAUTH_TOKEN` olmalı.
   Action girdisi `claude_code_oauth_token` kullanır; API key gerekmez.
3. Tam otomatik Claude döngüsü kapalıdır. Claude denetçidir; kritik PR ve faz sonu review kullanıcı tarafından tetiklenir.
   GitHub Claude review yalnız elle `workflow_dispatch` ile tetiklenir; PR açılışı,
   hazır hale gelmesi veya yeni push review başlatmaz. Fork PR'larına OAuth secret verilmez.
4. PR'ın CI ve yerel review sonuçlarını incele. Gerekirse Actions → Claude Review →
   Run workflow üzerinden `pr_number` girdisiyle elle GitHub review iste.
   Linux sunucu ve MariaDB CI aynen sürer; GitHub review isteğe bağlıdır.

Elle GitHub review çalışmasında checkout doğrudan PR head SHA'sına yapılır. Claude'un
nihai raporu ayrı adımda PR'a yorum yazılır; boş/hatalı sonuç veya araç izin reddi
varsa rapor "tamamlanamadı" diye yayınlanır ve job başarısız olur.

## CI kapsamı

- `ubuntu-latest`: CMake Release, yalnızca `game` + `db` hedefleri.
- `ubuntu-latest`: MariaDB 10.11 service, baz account/common/log/player/hotbackup
  şemaları ve tüm `sql/migrations/NNN_*.sql` dosyalarının sıralı uygulanması.
- Migration adı/sırası ve `m2dev-server/sql/` kopyaları kontrol edilir;
  level300, starmap, offline shop efsunları/indeksi ve 005 veri temizliği doğrulanır.
- MSVC istemci, quest ve gerçek sunucu açılışı Claude'un yerel review kapsamındadır.

Migration kontrolü yalnızca boş, ayrı test MariaDB instance'ında çalıştırılır:

```sh
python3 tools/ci/check_migrations.py --check-only
MYSQL_PWD='<test-instance-password>' python3 tools/ci/check_migrations.py --port 3306
```

Komut target şemalarda tablo varsa çalışmayı reddeder. Baz SQL dump'ları tabloları
silip oluşturabildiğinden üretim veya geliştirmenin mevcut DB'si kullanılmaz.

## FAZ 0 teslim kaydı

6 Ekim 2026'da `fix/phase-a-critical` main'e `--no-ff` ile merge edildi
(`a3e4cb43`); referans/plan commit'i `1bd16519` ile main ve fix dalı GitHub'a push edildi.
Kullanıcının istediği bu ilk main push, sonraki doğrudan push yasağının tek istisnasıdır.

`docs/reference/` PDF kaynakla byte olarak aynı (8.005.284 byte,
SHA256 başlangıcı `47351499a4cdb622`). Master plan özgün dosyayla byte olarak aynı.
MD/HTML referansları `git mv` ile taşındı; ham site verileri önceki Claude oturumundan
alındı. Eski blueprint güncel plana yönlendirir.

Altyapı PR'ı hazırlanırken Windows üzerinde ayrı localhost:33316 MariaDB 13.0.2
instance'ında beş baz şema ve 001–005 migration zinciri başarıyla uygulandı.
Şema assertion'ları ve 005'in sıfır mastery blob'unu temizleyip geçerli blob'u
koruması geçti. Ubuntu/MariaDB 10.11 sonucu GitHub CI üzerinden ayrıca doğrulanır.
YAML/Python sözdizimi, migration kopyaları ve faz görevlerinin kabul/elle test
başlıkları yerel olarak kontrol edildi. İstemci/quest ve gerçek oyun açılış testi
bu altyapı değişikliği için çalıştırılmadı; Claude yerel review'da raporlayacak.

PR'ın ilk CI turunda `*syslog*` ignore kuralının kaynak header'ı dışladığı görüldü.
Mevcut `syslog_rotate_sink.h` izlenir hale getirildi; arşiv klasörü yoksa oluşturulur,
arşivleme başarısızsa özgün log silinmez ve dosya açma/yazma hataları raporlanır.
Yerel MSVC ile normal rotasyon, eksik klasör, engellenmiş klasör/başarısız arşivleme
ve dosya açma hatası senaryolarındaki dört log koruma testi geçti.
`fe5642a6` CI turunda Ubuntu game+db ve MariaDB 10.11 testleri geçti;
sonraki commit'lerin geçerliliği PR'ın güncel head CI sonucuyla değerlendirilir.

[Faz görevleri](tasks/README.md) · [Review kriterleri](../CLAUDE.md)
