# M2DEV — geliştirme kuralları

Yeni mekanik eklerken nihor2.com veritabanında aynı isim/etki/aralık araması yapılır; birebir aynılık (isim, sayı, görsel veya adım adım aynı akış) engelleyicidir. Mekanik ve arayüz esinlenmesi serbesttir, ama uyarlanan her sistemin tasarım belgesinde "Farkımız / neden daha iyi" bölümü zorunludur (kullanıcı kararı, 2026-10-22).
Yetkili kapsam: `docs/MASTER_PLAN.md`; uygulama sırası ve kabul kriterleri: `docs/tasks/`.
Yeni sistemler `docs/design/VISION.md` ilkelerine uymalıdır. Nihor2/Celestial World/Origins2'nin birebir kopyası (isim, sayı, görsel veya aynı akış) engelleyici sayılır; esinlenip daha iyisini yapmak serbesttir.
Master plandaki eski `feature/<faz>` branch önerisi yerine aşağıdaki kurallar geçerlidir.

## Branch ve PR

- Branch biçimi: `codex/<faz>-<görev>` (örnek: `codex/phase-3-paragon`).
- Her faz ayrı PR olmalı. Bir PR'a bağımsız fazların uygulamalarını ekleme.
- `main` üzerinde geliştirme ve `main` dalına doğrudan push yasak.
- Codex PR'ları kendisi merge etmez; Claude incelemesi ve kullanıcı kararı beklenir.
- FAZ 0 için kullanıcının istediği ilk merge/push tamamlanmış tek seferlik istisnadır.
- Kullanıcının mevcut değişikliklerini, çalışma kopyalarını ve branch'lerini koru.

## Oyun ve protokol

- PvE odaklıdır. PvP, Azphel PvP ağacı, turnuva ve arena geliştirme.
- Yeni sistemleri `ENABLE_*` feature flag arkasına koy. Flag kapalı/açık derlemeyi,
  veritabanı erişimini, paketleri, istemci UI'ını ve geriye uyumluluğu birlikte değerlendir.
- Yeni sistemlerde chat command yerine tipli `CG/GC` paketleri kullan.
  Paket header, boyut, alt komut, enum ve flag uyumu sunucu/istemcide eşleşmeli.
- İstemciyi güvenilir kabul etme: sahiplik, maliyet, envanter, seviye/Paragon,
  antiflag, cooldown ve durum kontrollerini sunucuda yap.
- Eski chat command kullanan sistemlerin taşınmasını ilgili fazda tamamla.

## Veritabanı ve performans

- Migration yolu: `sql/migrations/NNN_*.sql`; aynı isimli kopya `m2dev-server/sql/`
  altında byte olarak aynı olmalı. Numaralar benzersiz ve sıralı olmalı.
- Uygulanmış migration'ı yeniden yazma; sonraki numarayla yeni migration ekle.
- Migration rezervasyonu yoktur; yeni PR açılırken güncel main'deki sıradaki boş numara alınır.
  İki PR çakışırsa ikinci merge edilecek PR numarasını rebase ile kaydırır.
  Main'e girmiş migration asla değiştirilmez/yeniden numaralanmaz.
  Lansman baseline ve canlı öncesi sıfır kurulum kararı: `docs/design/OVERHAUL_DECISIONS.md` K1.
- Item/yang transferinde transaction veya atomik koşullu yazma kullan;
  DB'de etkilenen satır sayısını doğrulamadan item/ödül verme.
- Ana oyun thread'inde ağır veya bekleten SQL çalıştırma; DB core/async kullan.
- Kalıcı veri ve paketlerde sabit genişlikli tip kullan. Windows x64'te `long` 32-bit'tir.
- VARBINARY verisini uzunluğunu kontrol ederek oku; buffer'ı sıfırla ve sınırları doğrula.

## Doğrulama ve teslim

- PR özeti, dosyalar, migration/deploy, derleme ve elle test sonuçlarını
  `.github/pull_request_template.md` biçiminde yaz. Çalıştırılmamış testi geçti sayma.
- Hafif CI yalnızca `ubuntu-latest` üzerinde CMake `game` + `db` derlemesi ve
  MariaDB migration testi yapar. MSVC istemci ve quest derlemesi CI kapsamına girmez.
- Claude yerel review'da sunucu/istemci ve gerekli quest derlemesini, migration'ı,
  `_oyna.bat` açılışını, syserr'i ve satır satır diff'i kontrol eder;
  sonucu PR'a yorum olarak yazar. Ayrıntılar `CLAUDE.md` içinde.
- İlk PR açıldığında kullanıcıya PR bağlantısını bildir; Claude'a yerel review
  kurulumu için iletilebilir. Review olmadan sonraki fazı tamamlandı sayma.
- Otomatik review secret adı `CLAUDE_CODE_OAUTH_TOKEN`; action girdisi
  `claude_code_oauth_token` olmalı. Token değerlerini dosyalara veya loglara yazma.

## Otomatik döngü — denetçi modeli

- Ana geliştirici Codex'tir; `docs/tasks/` sırasına göre fazları ilerletir.
  Her görev güncel `origin/main` tabanlı, zincirsiz `codex/<faz>-<görev>`
  branch'inde uygulanır ve doğrudan main'e Ready for review PR açılır.
- `codex-task` issue'ları ve `@codex` issue/PR yorumları uygulanır.
  Issue PR açıklamasında `Closes #N` ile bağlanır; mevcut PR varsa yeni PR açılmaz.
  Review düzeltmeleri aynı branch'e push edilir. Draft PR bırakılmaz.
- Bağımlı görev önceki PR merge edilene kadar bekler; ardından güncel main
  üzerine kurulur. Mevcut #3–#10 zinciri Claude'un belirttiği sırayla taşınır;
  önceki PR merge edilmeden bir sonraki PR main'e taşınmaz.
- Her PR'da Codex'in gerekli testleri ve GitHub CI (Linux game/db derlemesi
  ve MariaDB migration testi) yeşil olmalıdır. Çalıştırılmamış test geçti sayılmaz.
- Düşük riskli UI, doküman ve araç PR'larını CI yeşilse kullanıcı merge eder.
- Migration, `m2dev-server-src/src/db/`, item/yang/pazar/takas/ödül kodu veya
  CG/GC/GD/DG paket protokolü değiştiren PR'lar başlıkta `[KRİTİK]` taşır
  ve kullanıcının tetiklediği Claude review'ını bekler.
- Claude denetçidir; tam otomatik Claude review/merge döngüsü kapalıdır.
  Review'daki mimari talimatları bağlayıcıdır; teknik itiraz gerekçesiyle
  ilgili PR/issue yorumunda belirtilir.
- Her faz sonunda PR açıklamasına "Faz N tamam, Claude faz sonu review'ı bekliyor"
  yazılır; sonraki faza geçmeden faz sonu review beklenir.
- Codex PR merge etmez, main'e doğrudan push etmez. Kullanıcının değişiklikleri,
  branch'leri ve çalışma kopyaları korunur. `docs/design/VISION.md` ilkeleri bağlayıcıdır.
