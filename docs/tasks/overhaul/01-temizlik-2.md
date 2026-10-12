# Revizyon 01 — Temizlik-2

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 00 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

LC_Is dalları ve TR/EN dışı dil kullanımını eşdeğer davranışla temizle; kullanılmayan item_proto satırları ve monark/piyango/evlilik altyapısını çağıranlarıyla ayır.

## Kabul kriterleri

- [ ] Her kaldırma için çağrı/veri envanteri vardır; dinamik tüketiciler dahil doğrulanır.
- [ ] Kullanılan vnum veya oyuncu verisi kaybolmaz; uygulanmış migration değişmez.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] TR/EN yeni karakter ve mevcut karakterle giriş, görev, eşya adlarını kontrol et.
- [ ] DB kopyasında item sayıları ve ilişkileri önce/sonra karşılaştır; geri dönüşü dene.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 1 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.

## 12 Ekim uygulama kaydı

- Game LC_Is yolları TR/EN davranışına indirildi; istemci seçici, config,
  DumpProto, dağıtıcı ve PackMaker aynı dil sınırını uygular.
- 1503 takip edilen eski dil dosyası, dinamik tüketiciler ve gerçek araç
  çıktıları doğrulandıktan sonra kaldırıldı; TR/EN/common ve kullanıcı dosyaları korundu.
- Evlilik/düğün ve piyango üretici/DB/quest çağrı zincirleri ayrıldı. Eski
  evlilik object handler'ı pre-Lua kapıda reddedilir. Wire enum/header değerleri korunur.
- 007 migration beş eski tabloyu ve account premium alanını arşiv adına taşır;
  oyuncu/eşya/yang/ödül verisini silmez. 001–006 ve baseline değişmedi.
- Ayrıntılı çağrı/veri envanteri ve deployment/rollback:
  [TEMIZLIK_2_AUDIT.md](../../reference/TEMIZLIK_2_AUDIT.md).
- Yerel MSVC game/db ve UserInterface/DumpProto/PackMaker geçti. Native TR/EN,
  başlangıç koordinatları, karma koşullar ve emekli takı kapısı 7/7; eski quest kapısı biyolog ON/OFF
  2/2 geçti. İzole gerçek qc.exe ile 227 görev derlendi.
- UI: 27 sistem, 4 envanter ve 9 HUD layout kontrolü; PvE UI 5/5 ve
  Temizlik-1 regresyonları 3/3 geçti. Kaldırılan Arabic layout'ları aktif test
  manifestlerinden çıkarıldı; TR/EN kontrolleri korunur.
- Yerel vnum 2 sahiplik kontrolü bağlantı/okuma sağlayamadı. Bu PR proto tanımı
  veya sahip olunan item satırı silmez. `By TMP4` ve diğer adayların hedef DB
  sahiplik/dinamik drop/refine/shop kanıtı açık kalır.
- CI ve Claude review sonuçları PR'da kaydedilecek. `_start_server.bat`, syserr,
  gerçek TR/EN login/harita/relog ve DB yedeğinde kabul açık; yerel kurulum bu
  revizyonla değiştirilmedi. Faz 1 henüz tamamlandı sayılmaz.
