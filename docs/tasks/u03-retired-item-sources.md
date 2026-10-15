# U03 takip — emekli eşya üreticilerinin kapatılması

Durum: uygulama ve yerel regresyon tamam; kritik PR / CI / Claude review bekliyor.
Taban: #81, #85–#88 merge sonrası güncel main. #80'e bağımlı değildir.

## Kapsam ve davranış

#81'in kaldırdığı quest'lerin sahipli eşyaları silinmez. Eşya prototipleri, mevcut item ID'leri ve DB yükleme/transfer yolu korunur. Yeni normal/quest/configurable event drop, otomatik ödül ve NPC shop üretimi server tarafında kapatılır. Üretim tombstone listesi `retired_content_policy.h` içindedir: **118 vnum**, **24 etkinlik bayrağı**, #81'in **33 quest'i ve 4 eski üretici alias'ı**. Vnum'lar yeniden kullanılmaz.

- Eski DB/P2P event flag değerleri yüklenirken 0'a normalize edilir; okuma daima 0, varlık kontrolü false. Sıfırdan farklı yeniden etkinleştirme isteği DB'ye gönderilmez. Diğer event flag'leri değişmez. İşlem sırasında ağır SQL yoktur.
- Drop'a özel üretim kapısı bütün normal/quest/common/mob/metin/configurable drop adaylarında aynı tombstone listesini kullanır. Genel CreateItem değişmediği için mevcut kalıcı eşyanın yüklenmesi reddedilmez.
- Sayısal AutoGiveItem kapısı stacking'den önce çalışır. Mevcut LPITEM transferi korunur. Bu temizlik kalıcı emeklilik kararıdır; kapatılınca eski ödülleri tekrar açan bir ENABLE flag eklenmez.
- Normal NPC shop ve çok sekmeli shop tablosu emekli vnum'ları göstermez. Satın alma tarafındaki ek kapı bedelden/üretimden önce reddeder. Oyuncu pazarındaki mevcut eşya transferi yeni üretim sayılmaz ve bu kapsamda yasaklanmaz. Normal shop döngüsü atlanan kayıtta da tablo işaretçisini ilerletir; sonraki aktif ürün kaybolmaz.
- Special reward tablosundan 30 emekli ödül satırı çıkarıldı; etkilenen gruplar üretim okuyucusunun kesintisiz indeks beklentisine göre yeniden numaralandı. Diğer baytlar/legacy metin kodlaması korunur. Kalan ödüllerin göreli ağırlıkları korunur; emekli satırların çıkarılması kalanların toplam içindeki olasılığını artırır, yeni ağırlık tasarımı eklenmedi.
- Royal Tiger Crystal (38051) tablosu tüm ödülleri emekli olduğu için boşaldı; kristalin kendisi de tombstone listesine alındı ve Power Chest üreticisi kapatıldı. Mevcut kristal silinmez/tüketilmez; sıfır kurulum veya dönüşüm/iade kararı devam eder.
- Dışarıda kalmış eski special reward tablosu önce bütün olarak kontrol edilir. Karışık tabloda ilk ödül altın olsa bile emekli bir ödül varsa hiçbir yan etki uygulanmaz. Boş tablo da çekilişe girmez. Sahipli kutu başarısızlıkta tüketilmez.
- Stale derlenmiş #81 quest'leri ve bilinen eski alias üreticileri Lua çalıştırılmadan reddedilir; enable event flag'iyle açılamaz.
- Aktif training_mount dinamik hedef ürettiği için iki yükseltme yolunda `pc.is_retired_item(new_vnum)` kontrolü malzeme/eşya kaldırmadan ve socket değişiminden önce yapılır. NPC ticket-change zaten give_item2 dönüşü 0 ise bileti tüketmez.

Bu çalışma yeni ekonomi tasarımı, ücretli item shop veya bütün eski içeriğin silinmesi değildir. Genel CreateItem/admin DB yazımı engellenmez. Oyuncu verisi/tüm eski sistemlerin dönüşümü ayrı kabul kapısıdır.

## Kabul ve otomatik testler

- [x] Üretim politika listesindeki tüm vnum'larda drop factory ve pre-stack ödül kapısı allocation/yan etki uygulamıyor; modern toz ödülü çalışıyor.
- [x] DB'den kalan 1000 değerli emekli flag'ler drop yüzdesi üretmiyor; RequestSetEventFlag tekrar açma paketi göndermiyor; normal flag çalışıyor.
- [x] Normal ve çok sekmeli NPC shop emekli girdiyi atlıyor; sonraki aktif ürün kalıyor; oyuncu pazarındaki mevcut eşya korunuyor.
- [x] Karışık/boş reward tablosunda kısmi ödül verilmiyor.
- [x] Gerçek sunucu Lua VM'i ve üretim helper'ı ile gerçek iki mount yükseltme bloğu çalıştırıldı: emekli hedefte eşya/malzeme/socket değişmiyor; aktif hedefte eski akış sürüyor. Geçersiz vnum ve NaN reddediliyor.
- [x] Kaynak tabloları, sayısal/isimli satırlar, boşalan kaynak zinciri, indeksler ve aktif quest literal ödülleri derlenmiş politikayla kontrol edildi.
- [x] Güncel quest_functions ile yerel make.py / qc.exe: 196 görev sıfır hata.
- [x] Mevcut overhaul00 pre-Lua gate regresyonları ON/OFF: 2/2 geçti.
- [x] Yerel MSVC küçük regresyon CTest 3/3; üretim kapıları biologist/seal flag açık ve kapalı.
- [ ] Linux game/db tam derleme ve mevcut MariaDB 10.11/11.8 migration CI.
- [ ] Canlıdan önce sahipli eski vnum envanteri: sıfır kurulum veya dönüşüm/iade.
- [ ] Gerçek NPC alışverişi (yang/coin), kutu açılışı, drop/stack, relog/depo/posta/pazar; sunucu açılışı ve syserr.

## Dağıtım ve geri dönüş

Yeni migration yok; mevcut migration'lar ve oyuncu/ödül/proto tabloları değiştirilmedi. Game binary, special_item_group.txt, yeni pc helper'ını tanıyan quest_functions ve temiz make.py çıktısı birlikte dağıtılmalı. Hot reload yerine game restart gerekir; eski compiled object dizini temizlenmeli. Tek başına yeni quest'i eski sunucuya dağıtma.

Eski event flag DB değerleri bilinçli olarak silinmez; yeni binary bunları etkisiz okur. Eski binary'ye dönülecekse emekli flag'leri önce DB/GM işletim yoluyla 0'la; aksi halde eski kaynaklar tekrar açılır. Oyuncu eşyaları silinmediği için dönüşüm/iade verisi korunur. Kopya verili game açılışı ve oyun içi kabul henüz yapılmadı.

Faz U03 takip dilimi, Claude faz sonu review'ını bekliyor. Codex merge etmez.
