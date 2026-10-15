# U02 — GM test alanı

Durum: **review düzeltmeleri uygulandı; tam derleme ve oyun içi kabul bekliyor**
Branch: `codex/u02-gm-test-alani` / PR #80
Bağımlılık: U01 merge

## Kapsam

UNITY_PVE_PLAN.md §8'deki tüm test alanı istasyonları:
- Tek hedef kukla, mob grubu, metin taşı, boss, kısa zindan, efekt köşesi
- `ENABLE_DEV_TEST_LAB` feature flag (kapalı varsayılan)
- Tipli CG/GC paneli (chat command yok)
- Mühür seti, damga/yazıt, yemin, yoldaş rolü kitleri
- +0/+5 kıyas, hasar/cooldown/bağışıklık görüntüleme
- Sıfırlama, ekonomi yalıtımı, ışınlama ve güvenli çıkış

## Kabul

- [ ] İki farklı ekolle bütün istasyonlar test edilmiş
- [ ] Boss ve metin taşı test edilmiş
- [ ] Kısa zindan girip çıkılmış
- [ ] Relog/ölüm/kopma sonrası güvenli dönüş
- [ ] GM olmayan hesapla erişim reddedilmiş
- [ ] Pazar/posta/takas kapıları test alanında kapalı


## 15 Ekim 2026 — review düzeltmeleri

- Dünya konumu gerçek map 112 `Setting.txt` tabanına göre hesaplanır: `844800 + localX*100`; giriş `(857400, 12600)`.
- Yönetici oyun döngüsünde oluşturulur. Giriş/çıkış transferinde oturum korunur; gerçek kopmada dönüş konumu kaydedilir. Harita, karakter ayrılmadan imha edilmez. Yarım kalan transferlerin temizliği süre aşımıyla yapılır.
- Erişim yalnız `GM_IMPLEMENTOR` ve üstü. Ekonomi penceresi/işlemi açıkken giriş reddedilir.
- Test eşyaları bellekte geçicidir; DB'ye yazılmaz. Takas, satış, pazar, depo ve drop antiflag'leri taşır; her çıkış/gerçek kopma/yeni kitte silinir. Yang, toz veya üretim malzemesi verilmez.
- Kitler sınıf/ekole uygun çekirdek, destek ve yemin mühürleri içerir. +0/+5 mühür besleme seviyesidir; silah/zırh her ikisinde +0'dır.
- Özel test haritasında EXP, item/yang drop, görev öldürme akışı, başarım, hatıra, kontrat ve normal zindan/savaş bileti öldürme sayacı durdurulur. Test panelinin kendi hasar/kısa zindan sayaçları çalışır. Ölümde dönüş, `Dead()` bittikten sonraki yönetici güncellemesinde yapılır.
- Eski istemcinin C++ paket gönderme/alma kaydı ve Python callback'i bağlandı. `Ctrl+Shift+F9` test panelini açar; düz F9 mevcut zindan rehberi olarak kalır. Eksik paket bağlantısı/sunucuya gönderim hatası oyuncuya bildirilir.
- PR'daki kişisel istemci ayarları main sürümüne geri alındı; bu dosyalar PR farkında bulunmamalıdır.

## Çalıştırılan doğrulama

- MSVC Release küçük CMake test projesi / CTest: **3/3 geçti**. Ortak protokol/koordinat/GM/sayaç sınırları flag açık ve kapalı, gerçek kaynak bağlantıları ve Python gönderim hataları kontrol edildi.
- Değişen üç istemci C++ birimi için MSVC `/Zs /Y-` sözdizimi kontrolü; tam istemci bağlantılama yerine geçmez.
- Python UI dosyaları derleme kontrolünden geçirildi.
- Tam MSVC istemci derleme denemesi disk dolduğu için durdu; **başarılı sayılmadı**. Yalnız bu denemenin ürettiği ara dosyalar temizlendi.
- Gerçek sunucu açılışı, syserr ve aşağıdaki oyun içi senaryolar **çalıştırılmadı**. Tam oyun sunucusunun flag kapalı derlemesi de bu yerel testlerin kapsamında değildir.

## Deployment ve elle test kapısı

Migration yok. Flag varsayılan olarak kapalıdır. Açık derlemede hem sunucu hem eski istemcide `ENABLE_DEV_TEST_LAB`, `ENABLE_SEAL_VAULT` ve `ENABLE_EMBLEM_V2` birlikte kullanılmalıdır. Map 112 tabanı, özel haritayı oluşturacak aynı game core'da yüklenmeli (`MAP_ALLOW`/harita yönlendirmesi); başka core'a otomatik taşıma uygulanmadı. İstemcide ilgili harita asset'leri bulunmalıdır.

- [ ] Gerçek sunucu + tam istemci derlemesi; açılış ve syserr, flag açık/kapalı.
- [ ] Implementor olmayan GM ve normal oyuncunun sahte giriş paketi reddi.
- [ ] İki farklı ekolle beş istasyon, +0/+5 mühür etkisi ve gerçek slotlara takma/çıkarma.
- [ ] Mob grubu → metin → boss akışı, spawn hatası, sıfırlama.
- [ ] Giriş warp'ı boyunca oturum korunması; çıkışta eski konuma dönüş.
- [ ] Relog, bağlantı kopması, ölüm ve yarım kalan giriş/çıkış transferinde güvenli dönüş; haritada kimse varken harita imha edilmemesi.
- [ ] Kitler takas/satış/pazar/depo/drop edilemiyor; çıkış/kopma sonrası istemcide ve DB'de kalmıyor.
- [ ] EXP, yang, toz, görev/kontrat/başarım/hatıra ve normal zindan sayaçları lab öldürmelerinde değişmiyor.
- [ ] Tam envanter/kasa, art arda kit isteği ve geçersiz paket alanları.

Cooldown/bağışıklık telemetrisi, damga/yazıt ve yoldaş rolü kitleri ile VFX köşesindeki bütün efektlerin kabulü bu düzeltmelerle tamamlanmış sayılmaz. Faz U02, Claude faz sonu review'ı ve oyun içi kabulü bekliyor.
