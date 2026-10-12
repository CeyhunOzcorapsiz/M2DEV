# Revizyon 02 — Ayarlar

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 01 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

## Kapsam

DX9 WM_SIZING/WM_SIZE, üç pencere modu, çoklu monitör, çözünürlük ve konum; ölçek; arama/profil/uygula/iptal; kısayol/gamepad; yeniden bağlanma ve kanal değişimi.

## Kabul kriterleri

- [ ] UI %100/125/150 hit-test, kırpma ve tooltip testleri geçmeden açılmaz.
- [ ] Device reset kaynakları güvenlidir; iptal önceki ayarı geri yükler.
- [ ] Yeniden bağlantıda sahiplik, oturum ve zindan/ödül tekrarı sunucuda korunur.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

K16/K19 ayarları ilgili grafik dilimi gelene kadar hazır özellik olarak gösterilmez.
Grafik PR'ında şu kabul kriterleri ayrıca doğrulanır:

- [ ] Kısa/tam sayı, boyut/yalnız kritik/gizle; hit-stop kapatma, kamera kapatma/şiddet.
- [ ] Diğer oyuncu efektleri Tam/Sade/Kapalı; boss telegraph'ı hiçbir modda kapatılamaz.
- [ ] K17 otomatik aşama geçişi ayarı ve parti bekle davranışı; relog/iptalde tutarlı.

- [ ] Kenar sürükleme, minimize, alt-tab, monitör çıkarma ve üç mod/ölçek kombinasyonu.
- [ ] Bağlantı kes/relog: zindan ve ödül bir kez; ayar iptali ve kısayol çakışması.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 2 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
