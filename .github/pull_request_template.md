## Değişiklik özeti

- Faz / görev dosyası:
- Sorun ve yeni davranış:
- ENABLE_* flag (açık/kapalı davranışı):

## Dokunulan dosyalar

- Dosya veya modül ve değişiklik nedeni:
- CG/GC / DB / istemci uyumluluğu:

## Migration ve deployment

- Migration numarası veya "yok":
- `sql/migrations/NNN_*.sql` ve `m2dev-server/sql/` kopyası:
- Uygulama sırası, veri dönüşümü, yedek ve geri dönüş planı:

## Derleme sonucu

| Kontrol | Ortam / komut | Sonuç / kanıt |
|---|---|---|
| Sunucu game + db | Ubuntu CI / yerel | |
| Migration sırası ve kopyaları | İzole MariaDB | |
| İstemci MSVC (yerel Claude review) | | |
| Quest (gerekliyse yerel) | | |
| Sunucu açılışı ve syserr (yerel) | | |
| ENABLE_* açık / kapalı (gerekliyse) | | |

Çalıştırılmamış kontrolleri açıkça yaz; beklenen sonucu gerçekleşmiş gibi işaretleme.

## Elle test listesi

- [ ] İlgili görev dosyasının kabul kriterleri ve elle testleri
- [ ] Normal akış ve sınır değerler
- [ ] Geçersiz / tekrarlanan paket ve sunucu doğrulaması
- [ ] Item/yang/ödül yarış ve dupe senaryoları (uygunsa)
- [ ] Relog, kanal değişimi ve yeniden başlatma (kalıcı veri değişiyorsa)
- [ ] Antiflag / sahiplik / slot kontrolleri (item değişiyorsa)

## Claude review

- İncelenen head SHA:
- Yerel review sonucu / yorum bağlantısı:
- Açık bulgular ve çalıştırılamayan testler:

Codex bu PR'ı merge etmez; Claude review ve kullanıcı kararı beklenir.
