# Operasyon araçları (Revizyon 11, 1. dilim)

`tools/ops/m2ops.py`: yalnız Python ve MariaDB istemcisi (`mariadb`, `mariadb-dump`) gerektirir. Ücretli servis veya ek kütüphane yoktur.

- Şifre komut satırına yazılmaz; istemci `MYSQL_PWD` ortam değişkenini okur.
- Her komut 0 (iyi), 1 (uyarı veya fark) ya da 2 (kritik) ile çıkar. Böylece Windows Görev Zamanlayıcısı veya cron ile alarm kurulabilir.

## Komutlar

| Komut | Ne yapar |
|---|---|
| `backup --out D:\yedek --keep 14` | `account`, `common`, `log` ve `player` için tutarlı dump alır (`--single-transaction`; oyuncular kilitlenmez). Rutinler, trigger'lar ve event'ler dahildir. Gzip'ler, SHA-256 ve **tam satır sayıları** manifestini yazar, en yeni N yedeği tutar. Silme yalnız manifestli yedek klasörlerine dokunur. |
| `restore-drill --backup D:\yedek\<zaman>` | Yalnız **loopback ve boş** bir instance'a geri yükler (dolu hedefi reddeder). Checksum'ı doğrular, süreyi ölçer ve tablo satırlarını manifestle karşılaştırır. Fark varsa çıkış kodu 1'dir. |
| `health --ports 11000 13000 ... --syserr <yol>...` | Portları, DB bağlantısını ve syserr'in son satırlarındaki hata sayısını kontrol eder (eşikler `--syserr-warning`, `--syserr-critical`). JSON çıktı verir. |
| `audit [--day YYYY-AA-GG]` | GM başına komut sayısı ve **riskli komutlar** (`/i`, `/item`, `/give`, `/mail_item`, `/set` ...). Ticaretle alınan yang toplamı, hesap yaşıyla birlikte değerlendirilir: 7 günden genç hesaba ≥10M ya da herhangi bir hesaba ≥200M yang gelmesi **RMT işaretidir** (eşikler ayarlanabilir). `speed_hack` ve `hack_log` günlük sayıları da raporlanır. İşaretler kendiliğinden ceza vermez; GM inceler. İşaret varsa çıkış kodu 1'dir. |
| `economy [--day YYYY-AA-GG]` | Günlük yang girişi ve çıkışını `log.money_log` türlerine göre verir. Ayrıca toplam yang, **en zengin %1'in payı**, depodaki Mühür Tozu ve bekleyen posta sayısını raporlar. Net giriş toplam yang'ın `--inflation-threshold` oranını (varsayılan %2) aşarsa enflasyon alarmı verir (çıkış 1). |

Örnek (sunucu makinesinde):

```bash
python tools/ops/m2ops.py --port 3306 backup --out D:/m2dev-backup --keep 14
```

## Ölçülmüş prova (2026-10-14, MariaDB 13.0.2, izole)

- **Kaynak:** Tüm migration zinciri uygulanmış test DB'si (88 tablo, 8.623 satır). Yedek 15,0 sn sürdü.
- **Hedef:** Boş ikinci instance. Geri yükleme **4,3 sn** sürdü. **88 tablonun hepsinde satır sayıları birebir aynı** çıktı (`mismatches: {}`).
- **Gerçek veriyle tekrarlanmalı:** Canlı öncesi gerçek veri hacmiyle prova tekrarlanmalı ve süre yazılmalı. Plan §10 kabul kriteri budur.

## Önerilen zamanlama

| Görev | Sıklık |
|---|---|
| `backup` | 6 saatte bir; ayrı diske ya da makineye kopyalanmalı |
| `health` | Dakikada bir; çıkış 2 ise bildirim |
| `audit` | Günde bir, gece; çıktı GM kanalına gider |
| `economy` | Günde bir, gece. Rapor saklanır; alarm haftalık mutatör kararına girer (K21 §4). |
| `restore-drill` | Haftada bir, ayrı makinede |

## Henüz yok

- Oyun içi GM paneli; hareket kalıbı analizine dayalı bot tespiti.
- Sürümlü yamalayıcı.
- 1.000 sentetik istemcili yük testi.
- Kapalı beta telemetrisi.
- Barındırma kararı kullanıcıya aittir.
