# Posta Kutusu — Revizyon 03, dördüncü dilim

Ön koşul: #31 Hesap Deposu ve #33 (011, kilit sırası) merge edildi; taban güncel main.
Bu dilim, hazırlanmış bir eşyanın **kimliği, socket'leri ve bonuslarıyla** karaktere
özel bir posta kutusunda beklemesini ve tek bir atomik işlemle teslim alınmasını uygular.
Sıralama sonraki bağımlı PR'dır; Faz 3 henüz tamamlanmadı.

## Oyuncu akışı

- Envanterdeki kategori panelinde **Posta Kutusu** düğmesi pencereyi açar.
- Liste 30+1 satırlı seek cursor ile çekilir. Arama ad ve vnum üzerinden yapılır, sayfalama ve tooltip vardır.
- Her satırda kaynak (Sistem / Dolu çanta / Pazar iadesi / GM / Savaş Bileti) ve yaş ("bugün", "N gün önce") gösterilir.
- **Teslim al** seçilen postayı çantada eşyanın kapladığı ilk uygun dikey alana koyar.
- Posta karaktere özeldir; aynı hesabın başka karakteri teslim alamaz.
- Süre sınırı ve otomatik silme yoktur.
- Zamanlayıcıya bağlı eşyalar (gerçek zaman/giyilme süresi limitleri, UNIQUE) ve Ejderha Taşı (DS) eşyaları postaya **girmez**; eski davranışlarıyla (çanta/yer) kalır. Teslim alma eşyayı yeniden oluşturduğu için bunların saatleri bozulabilirdi.

## Kaynaklar (üreticiler)

| Kaynak | Davranış |
|---|---|
| `AutoGiveItem(LPITEM)` çanta dolu | Eşya yere düşmek yerine postaya gider (DS eşyaları hariç; onlar eski yol). Kapsam: pazar satın alma/iade yarışları, hazır sistem eşyaları |
| Savaş Bileti ödül talepleri | `GiveItemOrMail`: boş hücre yoksa ödülün tamamı postaya gider (yığın birleştirme kalanının yere düşmesi engellenir) |
| `/mail_item <ad> <vnum> [adet]` (GM_GOD) | Çevrimdışı karaktere de teslim; sonuç db syslog'unda |

`AutoGiveItem(vnum)` bilerek değiştirilmedi: çağıranların bir kısmı dönen item'a sonradan
socket yazıyor (balık, beceri kitabı, cube logu). Bu yollar ayrı görevde `GiveItemOrMail`'e taşınır.

## Kimlik, SQL ve cache sözleşmesi

- **Snapshot:** Posta satırı `item` ile aynı kolonları (`LIKE item`) taşır: orijinal item ID, adet, vnum, altı SQL socket, yedi bonus ve `ownership_revision`. Eşyanın bellekteki kopyası `SkipSave` ile ve DESTROY/SAVE göndermeden yok edilir.
- **Üretim:** Üretici INSERT'i alıcının var olmasını ve ID'nin `item` tablosunda canlı **olmamasını** şart koşar. Başarısız olursa tam snapshot `MAILBOX_SEND FAILED ... restore manually` olarak db syserr'e yazılır.
- **Trigger:** Postada bekleyen ID için `item` üzerine INSERT, UPDATE veya REPLACE yapılamaz. Bayat bir cache save'i ya da replay eşyayı geri getiremez.
- **Teslim alma** (`m2dev_mail_claim`, tek transaction):
  1. Ortak hesap kilidi, herhangi bir tutarlı okumadan önce alınır (011 dersi).
  2. Nonce kontrol edilir.
  3. Journal satırı yazılır.
  4. Sahiplik, layout, `item_proto` boyutu ve dikey çakışma denetlenir.
  5. Değişmez makbuz kopyalanır.
  6. Posta satırı silinir.
  7. Aynı ID ile `item` INSERT yapılır.

  Her adım `ROW_COUNT` ile doğrulanır. Hata olursa ROLLBACK: posta geri gelir, eşya oluşmaz.
- **Nonce:** Aynı nonce + aynı istek, journal'daki makbuzu döndürür (yanıt kaybına karşı). Aynı nonce + farklı istek `2` döner.
- **Game:**
  - Hedef hücre rezerve edilir ve PONG dışındaki bütün istemci paketleri donar (`IsStoragePending`).
  - Eşya DB onayından **önce** oluşturulmaz.
  - Belirsiz sonuç, kopma ya da 10 sn timeout karakteri kapatır; relog kalıcı SQL'i yükler. Tahmini teslim yapılmaz.
- **DB core:** Aynı SQL_PLAYER FIFO'sunda oyuncunun item cache'ini önce flush eder, ardından CALL'u çalıştırır. Başarıda eşyayı cache'e ekler. Item ID yüksek su seviyesi `mailbox_message` ve `mailbox_operation` tablolarını da kapsar (flag OFF iken de).

## Flag, protokol ve deployment

- `ENABLE_MAILBOX` varsayılan **OFF**. ON için `ENABLE_MATERIAL_STORAGE` gerekir; CMake bunu zorunlu kılar. Ortak hesap kilidi ve oturum fence'leri buradan gelir.
- GD SETUP'a `mailbox` alanı eklendi. game, auth ve db birlikte dağıtılır; flag uyuşmazlığında db peer'i reddeder.
- Paketler:

  | Paket | Yön | Header | Boyut |
  |---|---|---|---|
  | CG | istemci → game | 0x0340 | 17 B |
  | GC | game → istemci | 0x0341 | 1599 B |
  | GD | game → db (claim) | 0x90E2 | 48 B |
  | GD | game → db (send) | 0x90E3 | 121 B |
  | DG | db → game | 0xA0E2 | 1599 B |

  Hepsi `static_assert` ile sabit. İstemci ve sunucu `common/mailbox.h`'yi ortak kullanır.
- Migration `012_mailbox.sql`: kanonik ve deploy kopyası bayt bayt aynı. Kurulum yalnız tablo, trigger ve prosedür ekler; veri taşımaz. Geri dönüşte posta ve journal satırları **silinmez**.

## Doğrulama (bu PR)

| Kontrol | Ortam | Sonuç |
|---|---|---|
| Migration zinciri 001→012 + tüm fixture'lar | İzole MariaDB 13.0.2, `innodb_snapshot_isolation=ON` | Geçti |
| `check_mailbox` yarış dahil, art arda 10 tekrar | Aynı | 10/10 |
| game + db, flag ON | Yerel MSVC Release | Geçti |
| game + db, flag OFF | Yerel MSVC Release | PR açıklamasında |
| Linux game/db + MariaDB 10.11 ve 11.8 | CI | PR açıklamasında |

## Açık canlı testler

- [ ] Dolu çantayla pazardan satın alma veya iade, ardından postadan teslim alma ve relog.
- [ ] Savaş Bileti ödülü dolu çantayla; tekrar talep etme ödülü çoğaltmamalı.
- [ ] İki istemciyle aynı postayı teslim almak; teslim sırasında istemciyi öldürmek; DB'yi yeniden başlatmak.
- [ ] `/mail_item` ile çevrimdışı ve çevrimiçi karaktere gönderim; hatalı adın syserr'de görünmesi.
- [ ] 2 ve 4 sayfa layout, 1–3 hücreli eşya, sayfa sınırı ve UI ölçeğinde pencere.
