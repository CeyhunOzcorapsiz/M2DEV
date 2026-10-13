# Revizyon 03 — Envanter

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 02 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

4 sayfa/uint16 grid; ekipman pos dönüşümü; kategori/sıralama; malzeme ve hesap deposu; Posta Kutusu.

## Uygulama dilimleri

1. Dört sayfa/kategori, uint16 hücre ve quickslot, geri alınabilir offline DB
   dönüşümü; #28 kanal Busy notu. [Teslim ve açık canlı kontroller](../../reference/INVENTORY_LAYOUT.md).
   EQUIPMENT.pos göreli kaydedildiğinden kendisi kaydırılmaz; kemer hücreleri ve
   bunlara referans veren quickslot'lar birlikte dönüştürülür.
   #29 merge edildi; kalan canlı kontroller referans dosyasında açık tutulur.
2. Malzeme Deposu: hesap ortak ham malzeme bakiyesi, atomik yatır/çek,
   journal replay, tüketilen ID koruması, oturum/cache fence'leri ve aranabilir
   UI. [Teslim ve elle testler](../../reference/MATERIAL_STORAGE.md).
   #30 Claude onayıyla merge edildi; canlı kabul listesi açık tutulur.
3. Hesap deposu: orijinal ID/bonus/altı SQL socket'i korunarak atomik taşıma,
   sahiplik/antiflag, çok hücreli/dolu çanta ve iki karakter yarışı; nonce replay
   ve cache/oturum fence'leri. [Teslim ve elle testler](../../reference/ACCOUNT_STORAGE.md).
4. Posta Kutusu: kimlik/socket/bonus koruyan karakter postası, atomik ve nonce
   replay'li tek teslim, DB cache uyumu, dolu çantada hazır eşya ve Savaş Bileti
   ödüllerinin postaya gitmesi, GM `/mail_item`. [Teslim ve elle testler](../../reference/MAILBOX.md).
5. Sıralama ve birleştirme: önceden planlanan, çok hücreli/sayfa sınırlı düzen;
   sığmazsa yer değişmez; quickslot permütasyonu korunur; transfer beklerken
   çalışmaz. [Teslim ve elle testler](../../reference/INVENTORY_SORT.md).

İlk dilim bütün fazın tamamlanması değildir. Bağımlı PR güncel main'e kurulur;
stacked PR açılmaz. Depo/posta için yalnız pencere veya schema hazırlamak kabul
kriterlerini karşılamaz.

## Kabul kriterleri

- [ ] Paket ve slot aralıkları iki uçta uyumlu; negatif/taşan/başkasına ait slot reddedilir.
- [ ] Migration numarası PR açılırken sıradaki boş numaradır; [K1](../../design/OVERHAUL_DECISIONS.md) uygulanır, rezervasyon yoktur.
- [ ] Atomik taşıma ve DB etkilenen satır kontrolü; item kaybı/dupe yok.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Gerçek veri kopyasında her item ID/adet/konum önce/sonra karşılaştır.
- [ ] Dolu çanta, çok hücreli eşya, antiflag, eşzamanlı posta/depo/sıralama ve relog.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 3 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
