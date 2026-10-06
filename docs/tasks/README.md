# Faz görevleri ve PR sırası

Master plan tasarım kaynağıdır; yürütme kuralları için [AGENTS.md](../../AGENTS.md), review için [CLAUDE.md](../../CLAUDE.md) geçerlidir.
FAZ 0 main'e kullanıcı talebiyle gönderildi. İş birliği altyapısı `codex/phase-0-collaboration` PR'ında sunulur. Faz 1–12 uygulamaları bu altyapı PR'ının kapsamına girmez.

| Faz | Görev dosyası | Bağımlılık |
|---|---|---|
| 0 | [GitHub gönderimi](phase-00-github-gonderim.md) | — |
| 1 | [Teknik borç](phase-01-teknik-borc.md) | 0 |
| 2 | [1–300 deneyimi](phase-02-level300-deneyimi.md) | 1 |
| 3 | [Paragon ve Yıldız Haritası](phase-03-paragon.md) | 1 |
| 4 | [Dokuz efsun ve zanaat](phase-04-efsun-ve-kure.md) | 1 |
| 5 | [Mühür motoru, aura ve ruh](phase-05-muhur-motoru.md) | 3, 4 |
| 6 | [Göksel Yazıtlar](phase-06-goksel-yazit.md) | 5 |
| 7 | [Pet ve Ustalık](phase-07-pet-ustalik.md) | 3 |
| 8 | [Kadim Geçitler ve Kehanetler](phase-08-portal-kehanet.md) | 5, 7 |
| 9 | [Zindan ve Ödül Sandıkları](phase-09-zindan-merdiveni.md) | 8 |
| 10 | [Tılsım ve gear merdiveni](phase-10-gear-merdiveni.md) | 4 |
| 11 | [Sefer ve Sigiller](phase-11-sefer-sigil.md) | 9 |
| 12 | [Wiki, simülasyon ve denge](phase-12-denge-wiki.md) | 1–11 |

Her faz kendi PR'ında review edilir. Gerektiğinde aynı faz PR'ına küçük commit'lerle görevler eklenir; sonraki bağımlı faza başlamadan gerekli PR'lar kullanıcı tarafından merge edilir. Kabul/test kutuları gerçek kanıt olmadan işaretlenmez.

## Çözülecek plan kararları

- Faz 2'de ışınlanma yüzüğünün F5 ataması mevcut switchbot F5 ile çakışıyor. Tuş haritası uygulanmadan karar verilip belgelenmeli.
- Master plan 008 pet, 009 rün, 010 sefer, 011 portal numaralarını ayırıyor. Geliştirme bağımlılığı portalı seferden önce getiriyor; 010 olmadan 011 PR'ı açmak sıralı migration kuralına uymaz. Yeni migration'lar yazılmadan bu rezervasyonlar ve master plan birlikte güncellenmeli. 006–011 henüz mevcut migration dosyaları değildir.
- Referanstaki Nalantir P1500 kapısı, P1000 tavanlı uyarlama için özgün P1000+ koşuluna çevrilmeli.
- FAZ 0 PDF normal Git'e eklendi; Faz 1 LFS çalışması mevcut geçmişi yeniden yazmadan yapılır.

## Hafif CI ve yerel review

CI yalnızca Ubuntu'da game/db ve sıralı MariaDB migration testidir. MSVC istemci, quest, gerçek sunucu açılışı ve elle senaryolar Claude yerel review'undadır. İlk PR bağlantısı kullanıcıya bildirilir; kullanıcı Claude'un yerel review kurulumunu başlatır.

