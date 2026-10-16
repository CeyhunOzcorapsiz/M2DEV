# U04 — test veritabanı ayrımı ve eski fixture temizliği

Claude, `5893ad23` için yerel kod incelemesini onayladı. Önceki gerçek PC kabulü
geçerli; bu teslim review'daki veritabanını kirletme notunu düzeltir. Çalışma
dalı `codex/u04-pc-scene`; Actions/push/PR kullanılmaz.

## Yeni varsayılan

- DB: `127.0.0.1:3307`, ayrı MariaDB süreci/veri klasörü
  `build/unity-test-db/data`. Şema adları varsayılan `account`/`player`; aynı
  isimlerin farklı instance'ta olması geliştirme verilerini paylaşmaz.
- Fixture CLI'da SQL portu, şema adları, kullanıcı, CLI yolu ve manifest ayarlanır.
  Şema adları doğrulanır; sistem şemaları kabul edilmez. Manifest ve gerçek
  `@@port`/`@@datadir` eşleşmeli; veri klasörü bu çalışma kopyasının `build/`
  alanında olmalıdır. Kimlik kontrolü hesap oluşturulmadan ve kapatma yazımından
  önce yapılır. Yanlış/eksik manifest normal geliştirme DB'sine yazmayı engeller.
- Test auth/game varsayılanı `21000/21011`; yalnız otomatik test modu bu portları
  kullanır. Normal teknik panelin `11000/11011` akışı değişmez.
- Hazırlık aracı mevcut 3306'dan yalnız şemaları/rutinleri ve sabit izin
  listesindeki prototip verilerini okur. Hesap, oyuncu, item, görev, GM,
  posta/depo/pazar gibi kişisel kayıtlar taşınmaz. Yeni instance yalnız loopback'te
  dinler; mevcut hedef klasör silinmez veya tekrar import ile ezilmez.
- Deneme hesapları yalnız izole instance'ta BLOCK bırakılır. Geliştirme DB'sine
  yeni kayıt eklenmez. Tamamen silinecek test instance'ı için önce süreç durdurma,
  manifest/port/veri klasörü doğrulaması ve yalnız bu klasörü hedefleyen ayrı
  temizlik gerekir; araç otomatik recursive silme yapmaz.

Komutlar ve parametreler `rokin2-unity/README.md` içindedir. Yeni instance'taki
oyun sunucularının SQL ayarları da 3307'ye yönelmelidir; fixture'ı farklı DB'ye
bağlamak tek başına oyun sunucusunu taşımış sayılmaz.

## Doğrulama

- On bir Python testi geçti: yanlış port/veri klasörü, eksik manifest ve SQL
  identifier reddi; seçilen şemalarla oluşturma; eski/eksik/başarısız sonuç
  dosyasının başarı sayılmaması; bootstrap'ın mevcut/dış klasörü ezmemesi,
  kaynak/hedef portunun aynı olmaması ve kişisel tabloların kopyalanmaması.
- Güncel Windows Unity build geçti: 0 hata, 0 uyarı. .NET teşhis aracı derlemesi
  geçti: 0 hata, 0 uyarı. Bu sonuç izole sunucuyla oyun kabulü yerine geçmez.
- Gerçek MariaDB 13.0.2 üzerinde ayrı 3307 instance'ı kuruldu, kimliği doğrulandı.
- İki yeni deneme hesabı bu instance'ta oluşturulup sonunda BLOCK doğrulandı.
  Aynı anda kaynak 3306'da hesap/karakter sayısı 24/24 kaldı.
- `live_fixture.py --db-port 3306 ...` gerçek negatif denemede komut/hesap
  oluşturmadan çıkış 1 ile reddedildi.
- Önceki `U04_LIVE_ACCEPTANCE_2026-10-16.md` tarihsel kayıttır; oradaki 3306
  kullanımı bu teslimin yeni varsayılanı değildir. Mühür/loot/relog için yeni
  sonuç kaydı ayrıca üretilecektir; bu hazırlık o kapıların geçtiği iddiası değildir.

## Geliştirme DB'sindeki eski hesap 23 ve 24 için temizlik planı

**Durum: planlandı; bu teslimde geliştirme DB'sinden kayıt silinmedi.**

Beklenen sahiplik (16 Ekim kabul kaydı):

| Hesap ID | Login | Oyuncu ID | Son durum |
|---|---|---|---|
| 23 | `u04probe85c4a02ed224` | 23 | BLOCK |
| 24 | `u04probe1c87906e453b` | 24 | BLOCK |

Uygulama sırası:

1. Auth/game/DB çekirdeklerini durdur; yeniden bağlanma ve gecikmiş cache yazımı
   kalmasın. 3306'nın gerçek geliştirme instance'ı olduğunu kontrol et. Tutarlı
   yedek ve yalnız bu iki hesaba ait kayıt dökümü al; şifre/kimlik değerlerini
   genel rapora koyma.
2. **ID + tam login + is_testor + BLOCK + karakter/account_id ilişkisini** birlikte
   doğrula. Herhangi bir uyuşmazlıkta silme. Yalnız `u04probe%` veya ID aralığıyla
   toplu silme kullanma. ID 1/2 ve diğer kullanıcılar kapsam dışıdır.
3. `player_index` dört slotunu, oyuncu kayıtlarını, item sahipliğini ve bağlı
   quest/skill mark/emblem/loadout/material/account storage/mailbox/budget gibi
   gerçek tablo ilişkilerini `information_schema` ile çıkar. Üçüncü bir hesaba
   item/posta/takas aktarımı varsa otomatik temizlemeyi durdur; ortak hesap veya
   audit kayıtlarını sahipliği kanıtlamadan silme. İki test hesabına verilmiş
   eski login quest ödülleri de plana dahildir.
4. İncelenebilir bir dry-run raporu üret: tablo başına PK/ilişki ve satır sayısı.
   FK'leri kapatmadan, dar sahiplik koşullarıyla bağlı kayıtları en içten dışa
   sil. InnoDB işlemlerini transaction ve etkilenen satır kontrolüyle yürüt;
   Aria `player_index` için tüm işlemi atomikmiş gibi raporlama. Ayrı geri alma
   dökümü ve adım sonrası doğrulama kullan.
5. Kalan bağlantıları/kalıntıları, player_index slotlarını ve önce/sonra diğer
   hesap sayılarını karşılaştır. Sunucu yeniden açıldıktan sonra cache'in
   silinmiş test kaydını geri yazmadığını doğrula. Sonucu ayrı yerel commit ve
   raporla teslim et; başarısız adımda silmeye devam etme.

Diğer eski fixture'lar 3–22 bu iki hesabın temizliğine gizlice dahil edilmez;
istenirse aynı sahiplik incelemesiyle ayrı temizlik listesine alınır.
