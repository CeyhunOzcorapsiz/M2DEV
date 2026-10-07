# Faz görevleri ve PR sırası

## Güncel sıra — 8 Ekim büyük revizyon

Kullanıcının onayladığı [Büyük Revizyon Planı](../design/OVERHAUL_PLAN.md)
uygulanır: [Temizlik-1 → Live-ops görevleri](overhaul/README.md).
Aşağıdaki eski faz listesi tarihsel referanstır. Açık #4–#10 PR'lar korunur;
bağımlılık merge edilmeden sonraki halka main'e taşınmaz. Yeni revizyon
PR'ları doğrudan güncel main tabanından açılır.

Master plan tasarım kaynağıdır; yürütme kuralları için [AGENTS.md](../../AGENTS.md), review için [CLAUDE.md](../../CLAUDE.md) geçerlidir.
Yerel kurulum hedefi, gerçek tamamlanma kuralı ve günlük uygulama sırası:
[canlı uygulama planı](../LIVE_IMPLEMENTATION_PLAN.md).
FAZ 0 main'e kullanıcı talebiyle gönderildi. İş birliği altyapısı `codex/phase-0-collaboration` PR'ında sunulur. Faz 1–12 uygulamaları bu altyapı PR'ının kapsamına girmez.

| Faz | Görev dosyası | Bağımlılık |
|---|---|---|
| 0 | [GitHub gönderimi](phase-00-github-gonderim.md) | — |
| 1 | [Teknik borç](phase-01-teknik-borc.md) | 0 |
| 2 | [1–300 deneyimi](phase-02-level300-deneyimi.md) | 1 |
| 3 | [Paragon ve Yıldız Haritası](phase-03-paragon.md) | 1 |
| 4 | [Dokuz efsun ve zanaat](phase-04-efsun-ve-kure.md) | 1 |
| 5 | [Mühür motoru, aura ve ruh](phase-05-muhur-motoru.md) | 3, 4 |
| 6 | [Göksel Yazıtlar](phase-06-goksel-yazit.md) | 5, 7 (migration sırası) |
| 7 | [Pet ve Ustalık](phase-07-pet-ustalik.md) | 3 |
| 8 | [Kadim Geçitler ve Kehanetler](phase-08-portal-kehanet.md) | 5, 7 |
| 9 | [Zindan ve Ödül Sandıkları](phase-09-zindan-merdiveni.md) | 8 |
| 10 | [Tılsım ve gear merdiveni](phase-10-gear-merdiveni.md) | 4 |
| 11 | [Sefer ve Sigiller](phase-11-sefer-sigil.md) | 9 |
| 12 | [Wiki, simülasyon ve denge](phase-12-denge-wiki.md) | 1–11 |

Her faz kendi PR'ında review edilir. Gerektiğinde aynı faz PR'ına küçük commit'lerle görevler eklenir; sonraki bağımlı faza başlamadan gerekli PR'lar kullanıcı tarafından merge edilir. Kabul/test kutuları gerçek kanıt olmadan işaretlenmez.

## Modern UI ek kapsamı

Kullanıcının 2026-10-06 talebi için [UI modernizasyon planı](../UI_MODERNIZATION_PLAN.md)
uygulanır. İlk bağımsız PR: [UI-00 ortak altyapı ve pazar pilotu](ui-00-modern-foundation.md).
İkinci bağımsız PR: [UI-01 envanter, ekipman ve tooltip](ui-01-inventory-tooltip.md).
Üçüncü bağımsız PR: [UI-02 HUD, hedef, minimap, parti ve görev](ui-02-hud-target-minimap.md).
Dördüncü bağımsız PR: [UI-03 sunucu verili zindan/boss rehberi](ui-03-dungeon-journal.md).
Beşinci bağımsız PR: [UI-04 grafik, ses ve yerel oyun ayarları](ui-04-settings.md).
Altıncı bağımsız PR: [UI-05 sistem ekranları ve ortak diyaloglar](ui-05-system-dialogs.md).
Envanter/eşya, HUD, zindan/boss, grafik ayarları ve diğer ekranların kabul/elle test
kriterleri UI planında bulunur. Oyun fazları tamamlandı sayılmaz.

## Çözülecek plan kararları

- Faz 2'de ışınlanma yüzüğünün F5 ataması mevcut switchbot F5 ile çakışıyor. Tuş haritası uygulanmadan karar verilip belgelenmeli.
- Güncel schema sırası: 009 pet → 010 rün → 011 portal → 012 sefer. FAZ 7 pet, FAZ 6 ründen önce uygulanır; portal/sefer rezervasyonları içerik bağımlılığına göre düzeltildi. 007–012 henüz uygulanmış migration dosyaları değildir.
- Referanstaki Nalantir P1500 kapısı, P1000 tavanlı uyarlama için özgün P1000+ koşuluna çevrilmeli.
- FAZ 0 PDF normal Git'e eklendi; Faz 1 LFS çalışması mevcut geçmişi yeniden yazmadan yapılır.

## Hafif CI ve yerel review

UI-00 sonrası bağımsız gezinme dilimi: [NAV-01 Sistem Merkezi](ui-nav-01-system-hub.md).
Mevcut ekranlarla arama/favori sağlar; gameplay fazlarını veya UI-01–06
merge sırasını atlamaz. Planlı özellikler hazır olarak açılmaz.

CI yalnızca Ubuntu'da game/db ve sıralı MariaDB migration testidir. MSVC istemci, quest, gerçek sunucu açılışı ve elle senaryolar Claude yerel review'undadır. İlk PR bağlantısı kullanıcıya bildirilir; kullanıcı Claude'un yerel review kurulumunu başlatır.


7 Ekim sıra güncellemesi: FAZ 1 transaction şeması bağımlılık nedeniyle 006
numarasını alır. Eski 006–011 rezervasyonları 007–012 oldu. Uygulanmış 001–005
dosyaları değiştirilmez. Son canlı uygulama planında portal/sefer sırası 011 portal / 012 sefer olarak
çözüldü; araya sahte migration eklenmez.

## Video kaynaklı tasarım görevleri

[DESIGN-01](design-01-nihor-video-modernization.md): 8 Ekim yerel Nihor kayıt analizi,
NAV-01 ilk dilimi ve faz başına özgün UI/sistem kabul kriterleri. Mevcut faz
bağımlılıkları ve PR merge sırası korunur; bu bir tamamlanmış oyun sistemi değildir.
