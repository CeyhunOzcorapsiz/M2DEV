# Malzeme Deposu — Revizyon 03, ikinci dilim

Ön koşul: #29 dört sayfa/uint16 envanter dilimi main'e girdi. Bu dilim hesap
ortak **ham malzeme bakiyesini** uygular; normal eşya hesap deposu, Posta Kutusu
ve sıralama sonraki bağımlı PR'lardır. Faz 3 henüz tamamlanmadı.

## Oyuncu akışı

Envanterdeki Malzeme Deposu düğmesi çanta ve depo listelerini açar. Büyük
pencerede iki liste yan yana, dar ekranda sekmelerle gösterilir. Arama malzeme
adı veya vnum ile bütün depo kayıtlarında çalışır. Depoya seçilen yığının
tamamı aktarılır; geri çekme 1–200 adet ve boş bir envanter hücresi gerektirir.
Gönderilen işlem sonuçlanmadan düğmeler tekrar gönderim yapmaz. Pencereyi
kapatmak işlemi iptal etmez veya ödül vermez.

Yalnız stackable, tek hücreli ITEM_MATERIAL / ITEM_RESOURCE kabul edilir.
Proto limiti, vnum aralığı, GIVE/SAFEBOX antiflag'ı, socket veya bonus varsa
reddedilir. DB'de istemci paketinde bulunmayan socket3–5 de kontrol edilir.
Hesap başına en fazla 512 aktif tür; tür bakiyesi teknik uint32 sınırındadır.
Bu bir çok sayfalı eşya çantası değildir; nitelikli eşyalar bakiyeye çevrilmez.

## Atomik taşıma ve kopma

- Yatırma: sahipli snapshot önce kaydedilir. Eşya haritaya bırakılmadan özel
  geçici alana alınır, kaynak hücresi ayrılır ve işlem sırasında PONG dışında
  istemci istekleri durdurulur. DB FIFO önceki item cache yazmalarını tamamlar.
  Tek transaction kaynak satırı siler, tüketilen ID'yi kaydeder ve bakiyeyi
  artırır. Etkilenen satır sayıları doğrulanır. Kesin ret aynı eşyayı eski
  hücresine geri koyar; başarı bellekteki geçici eşyayı SQL silme göndermeden kaldırır.
- Çekme: yeni ID ve boş hücre ayrılır; DB transaction bakiyeyi düşürüp item
  satırını oluşturur. Başarılı DB cevabı gelmeden bellekte eşya oluşturulmaz.
- Her işlemde sunucunun ürettiği 16 byte nonce, hesapla birlikte kalıcı
  journal anahtarıdır. Aynı intent tekrarlandığında önceki sonuç döner;
  farklı intent aynı nonce ile yeni transfer yapamaz.
- Sonuç belirsizse, süre aşarsa veya DB bağlantısı koparsa tahmini iade/ödül
  yapılmaz. Karakter kapatılır, relog kalıcı SQL durumunu yükler. Kaynak ID
  tombstone'ları INSERT/UPDATE/REPLACE ile eski kayıt dirilmesini engeller.
- Item save descriptor/peer/hesap oturumuyla eşleşir. Cache'e girmemiş SAVE
  önce guarded UPSERT yapar; geç cevap DESTROY'dan sonra cache'i diriltemez.
  SAFEBOX/MALL hesabın namespace'inde kalır; eski oyuncu cache'i çıkarılır.
- DB restart / flag OFF sonrasında ID aralığı yüksek su seviyesi item,
  retired-item ve operation tablolarından birlikte hesaplanır. Tombstone ve
  journal kayıtları güvenli ID devri tasarlanmadan silinmemelidir.

Liste istekleri 40 satırlı cursor sayfaları kullanır. Game tarafında 2 saniyede
64 istek sınırı, DB'de sınırlı hesap işlem/listesi ve bekleyen item-save
fence'leri bulunur. Game ana thread'inde senkron SQL yoktur. Katalog yalnız DB
başlangıcında gerçek protolardan kurulur.

## Protokol ve deployment

`ENABLE_MATERIAL_STORAGE` varsayılan OFF; ON için iki uçta
`ENABLE_INVENTORY_OVERHAUL`, sunucuda `ENABLE_PLAYER_SAVE_SESSION_GUARD`
gereklidir. CG 0x0320 / GC 0x0321, GD 0x90E0 / DG 0xA0E0 kullanılır.
Request 21, GC result 516, GD request 45, DG result 516 byte; sabit genişlikli
tipler, header/uzunluk/alt komut/adet sınırları doğrulanır. Chat command yoktur.

GD SETUP material capability byte'ı OFF derlemede de bulunur; ON'da recovery
login kayıtları PID/descriptor içerir. Uyumsuz capability veya eksik kayıt
bağlantıyı kapatır. Bekleyen transferi olan karakter recovery kaydına alınmaz;
diğer karakterlerin item-save oturumu yeniden bağlanır. **Game/auth/db ve
istemci birlikte yeniden derlenip dağıtılmalıdır; karışık binary desteklenmez.**

Canlı veri yedeği ve bakım penceresi olmadan migration çalıştırmayın. Tüm
yazarlar kapalıyken önce 008 ve `CALL player.m2dev_set_inventory_pages(4)`,
sonra byte eş kopyaları olan `009_material_storage.sql` uygulanır. Postfix
kullanılan player tabloları bu flag için desteklenmez. Migration kendi başına
eşya taşımaz veya özelliği açmaz. OFF'a dönüşte bakiyeler saklanır; depoda
bakiyesi olan hesaplar varken dört sayfa geri dönüşü ayrı bakım ve veri
kontrolü gerektirir. 009 tablolarını/trigger'larını silmek güvenli rollback değildir.

## Doğrulama ve açık elle testler

`tools/tests/material_storage/` gerçek production game transfer metodunu,
DB save-result/SETUP denetimlerini ve Python UI sınıfını test eder. SQL testi
`tools/ci/check_material_storage.py`, yalnız boş izole MariaDB üzerinde
migration runner ile çalışır: journal replay, iki bağlantılı çekme yarışı,
sahiplik, socket/bonus, çok hücreli doluluk, uint32 tavan ve journal hatasında
tam rollback. CI Linux game/db + MariaDB olarak kalır; istemci/quest CI yoktur.

Bu testler gerçek oyun oturumunun yerine geçmez. Claude review / elle kabul:

- [ ] Gerçek veri kopyasında yatır/çek öncesi sonrası toplam adet, ID ve konumu karşılaştır.
- [ ] Aynı hesabın iki karakteri/kanalı; bekleyen save, transfer, relog ve DB restart yarışı.
- [ ] Paket veya COMMIT cevabında kopma, 10 saniye timeout, cache flush ve eski SAVE sonrası ID dirilmemesi.
- [ ] Savaş, stun, ölüm, quest, ticaret, depo, pazar, kanal değişimi ve ışınlanma sırasında ret.
- [ ] Dolu/çok hücreli çanta, tüm sayfalar, quickslot, antiflag/bonus/socket ve miktar sınırları.
- [ ] 512 tür / 40 satır sayfalama, ad/vnum araması, dar ekran, kapanma/açılma, flag OFF UI.
- [ ] `_start_server.bat` açılışı, syserr ve iki uçta uyumsuz flag/SETUP'ın kapanması.

Canlı kuruluma bu dilim kopyalanmadı ve özellik açılmadı. Kod kabulü [KRİTİK]
PR'ın Claude review'ını ve kullanıcı merge kararını bekler.

## #32 — Snapshot isolation kilit sırası düzeltmesi

009 uygulanmış kurulumlarda, bütün yazarlar kapalı ve yedek doğrulanmışken
`011_material_transfer_lock_first.sql` uygulanır. Bu migration yalnız
`m2dev_material_transfer` prosedürünü DROP + CREATE ile değiştirir; hesap
kilidi START TRANSACTION'dan sonraki ilk ifadedir. Böylece oyuncu/layout
okuması kilit beklemesinden önce eski snapshot açmaz. 009 ve mevcut veri,
trigger, journal/nonce sözleşmesi değiştirilmez. DDL otomatik commit yapar;
başarısız uygulama halinde yazarlar tekrar açılmadan prosedür doğrulanmalıdır.

CI, MariaDB 10.11 ve 11.8'de bütün migration ve iki depo yarış testlerini
çalıştırır. 11.8 testi snapshot isolation ON doğrulaması yapar. Malzeme yarışı
başlamadan hesap satırı üçüncü bir bağlantıyla tutulur; iki CALL'ın da kilitte
beklediği doğrulanır. Sonuç tam olarak bir başarılı teslim ve bir yetersiz
bakiye cevabı olmalıdır; 1020/Unknown veya bağlantı hatası başarı sayılmaz.
