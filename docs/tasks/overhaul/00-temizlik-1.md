# Revizyon 00 — Temizlik-1

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: yok; mevcut UI zincirinden bağımsızdır.

## Kapsam

Eski biyolog ödül yolunu ve tekrar girişini kapat; kullanılmayan istemci modüllerini ve kopya kısayolları kaldır; PvP kontrollerini gizle; olay işleyicilerinin çağıranlarını denetle.

## Kabul kriterleri

- [ ] Eski quest object dosyası kalsa bile C++ biyolog açıkken ikinci ödül çalışmaz; eski kalıcı ilerleme silinmez.
- [ ] Kaldırılan modüllerin çalışan import/callback tüketicisi yoktur.
- [ ] PvE UI ve F5–F12/U/Y/X mevcut tekil kısayolları doğrulanır.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

## Elle test

- [ ] Eski biyolog son ödül durumuyla login, NPC chat, item teslimi ve relog: eski ödül verilmez.
- [ ] C++ biyolog ekranı/teslimi, envanter ve sistem kısayollarını dene.
- [ ] PvP seçenekleri/hizalama görünmez; ticaret/parti/istek filtreleri çalışır.

## Teslim

### Uygulama kaydı — 2026-10-08

- Eski biyologun 10 seviye görevi, ödül kontrolü, sıfırlama ve iki yedek quest
  kaynağı kaldırıldı; aktif `locale_list` içindeki 11 kayıt temizlendi.
  `ENABLE_BIOLOGIST_SYSTEM` açıkken ortak `ExecuteQuestScript` girişindeki
  emeklilik kontrolü, eski `object/` dosyaları veya tekrar açılan event flag
  üzerinden bu 12 quest kimliğinin Lua kodunu çalıştırmasını engeller.
- Flag kapalı derlemede bu yeni engel yoktur; kaldırılan quest kaynakları ve
  manifest kendiliğinden geri gelmez. Eski biyolog geri dönüşü ayrı, tutarlı
  kaynak/manifest/binary teslimi gerektirir. Modern biyolog açıkken eski
  quest'lerin tekrar devreye alınması desteklenmez.
- Eski quest flag/affect kayıtları, mevcut C++ biyolog ilerlemesi ve geçmiş
  ödüller silinmedi. Bu PR geçmişte iki sistemden kazanılmış bonusları otomatik
  birleştirmez veya geri almaz; canlı veri uzlaştırması ayrı review kararıdır.
- Beş kullanılmayan istemci modülü (`cw_player`, `cw_switchbot`, `cw_lootfilter`,
  `uiparagon`, `test_affect`) ve bunları yeniden üreten iki eski araç kaldırıldı.
  Kalan root/native istemci import taraması yapıldı. `uiauction.py` ve takipli
  istemci `.pyc` bu tabanda yok; yerel derleme önbellekleri oyun kaynağı sayılmadı.
- F5–F12/U/Y tekrar atamaları kaldırıldı; F5 switchbot ve X/F7 Yıldız Haritası
  işlevleri korunur. F5 Keşif Haritası ataması Ayarlar görevinde çakışma çözümüyle gelir.
- PvE açıkken oyun seçeneklerindeki dört PK düğmesi ve etiketi gizlenir;
  eski seçenek ekranı, Ctrl+B yolu, PK bildirimi/isim unvanı ve hizalama tooltip'i
  engellenir. Çocuk adları yükleyici/önceki UI paket uyumu için korunur.
- `xmas_*`, `lover_*`, GuildWar callback'leri ölü değil: `questmanager.cpp`,
  `marriage.cpp`, `wedding.cpp`, `PythonNetworkStreamPhaseGame.cpp` çağırıyor.
  Bunlar çağıranlarıyla Temizlik-2 / lonca baskını dönüşümüne taşınır; bu
  bağımlılık kaldırılmadan silme, çalışan native callback'leri bozardı.

### Kanıt ve canlı kabul

- Python: `tools/tests/overhaul00/check_cleanup.py` 3/3;
  `tools/tests/check_pve_ui.py` 5/5 geçti.
- Native CTest: `tools/tests/overhaul00/`, gerçek üretim fonksiyonunun Lua
  öncesi kontrol bloğu kullanılarak biyolog ON/OFF 2/2 geçti. Event flag ile
  tekrar etkinleştirme, normal görev ve global görev kapatma birlikte test edildi.
- Quest: güncel manifest ayrı `m2dev-server-src/build/overhaul00-quest-stage`
  klasöründe gerçek `qc.exe` ile derlendi; exit 0. Log:
  `m2dev-server-src/build/overhaul00-quest-build.log`.
- Yerel MSVC ve bu head'in CI sonuçları PR'da kaydedilir. Stub/harness testleri
  gerçek oyunculu çift ödül/relog/etkileşim kabulünün yerine geçmez.
- SQL migration veya oyuncu DB yazımı yok. Dağıtım henüz yapılmadı. Review
  sonrası önce yedek alınıp tam sunucu yeniden başlatması planlanmalı; çalışan
  Lua coroutine'leri için yalnız quest reload yeterli teslim yöntemi değildir.
  Yeni `game` binary + temiz derlenmiş quest `object/` + root paketi birlikte
  uygulanır. Kök istemci paketi temiz yeniden üretilir; silinen kaynakların
  eski paket/bytecode girdileri kalmamalı. Geri dönüşte aynı sürüm seti kullanılır.
- Yerel kaynak yedeği: `m2dev-server-src/build/overhaul00-before-cleanup.zip`;
  Git geçmişi de kaynakları korur. Kullanıcıya ait `docs/IMPLEMENTATION_PLAN.md`
  bu değişikliğe dahil edilmez.

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 0 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
