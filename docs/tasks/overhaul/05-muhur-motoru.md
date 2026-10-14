# Revizyon 05 — Mühür motoru

Kaynak: [Büyük Revizyon Planı](../../design/OVERHAUL_PLAN.md).
Taban: güncel origin/main. Ön koşul: Revizyon 04 kabul/review ve merge; gereken eski fazlar ayrıca kontrol edilir.

Karar kaynağı: [K9–K19](../../design/OVERHAUL_DECISIONS.md), Issue #21; eski çelişen kurallar iptal.

## Kapsam

ENABLE_EMBLEM_V2; önce savaşçı 24 mühür, sonra diğer 12 ekol; 16 çekirdek/ortak destekler; rezonans, Yemin/Hatıra/yoldaş rolü; Arts kusurları ve simülatör.

## Uygulama dilimleri

1. Motor: `ENABLE_EMBLEM_V2`, 16 çekirdek, destekler, rezonans, 11 yeminden 9'u tam (Sezgi geçici, Saat K17'yi bekliyor), K3 tipli paketler, HUD, Arts'ın devreden çıkması. [Teslim](../../reference/EMBLEM_ENGINE.md).
2. `tools/emblem_sim.py` ve denge ayarı: tam yapıda 16 ekolün hepsi en az bir senaryoda ilk 3'te. [Teslim](../../reference/EMBLEM_ENGINE.md#denge-simülasyonu-toolsemblem_simpy).
3. K11 Yoldaş rolleri: Toplayıcı, Muhafız, Avcı (Kâşif keşif sistemini bekliyor). [Teslim](../../reference/EMBLEM_ENGINE.md#yoldaş-rol-mührü-k11). 
4. K10/K22 Hatıralar: 16 boss ailesi, hesap geneli koleksiyon (017), 4 yuva. [Teslim](../../reference/MEMORIES.md).

## Kabul kriterleri

- [ ] 96 mühür davranışı veriyle eşleşir; tek çekirdek/tekrar ID yasağı/3 ve 6 rezonans yığılmaması.
- [ ] Hesaplanmış tamsayılar değiştirilir; paylaşılan CSkillProto mutasyona uğramaz.
- [ ] Ölüm/warp/logout ve VID yeniden kullanımı güvenli; proc özyinelemesi ve PvP yok.
- [ ] art_hud/art_vfx aktarımı yeni tipli CG/GC tasarımına geçirilir; chat command eklenmez.
- [ ] ENABLE açık/kapalı davranışı ve tipli paket uyumu değerlendirildi.
- [ ] Linux game/db + MariaDB CI ve yerel MSVC istemci/sunucu geçti.
- [ ] Ekonomi/protokol/migration değişikliği [KRİTİK] PR ve Claude review aldı.

- [ ] K13 0–5 yeni çekirdekleri, sabit ID'ler; toggle/ışınlanma zinciri/ölüm patlaması eski yolları yok.
- [ ] K9 koşullar sunucuda; parti pulse mesafesi, telegraph olay ID'si, genel 5 sn/Tek Nefes 60 sn kefaret.
- [ ] K10 ilk boss hesap koleksiyonu/Normal-Usta-Efsane upgrade idempotent; K11 aktif roller, stat/EXP çarpanı yok.
- [ ] K19 uzak ekol/damga metadata tipli GC tasarımına bağlanır; hasar paketinin sözleşmesi değişmez.
- [ ] Ejderha Nefesi yanık tavanı 5; Fırtına Yükü'nde felç alanı yok.

## Elle test

- [ ] Her handler ON/OFF birim testi, kuklada gerçek hasar ve simülasyon karşılaştırması.
- [ ] Boss/metin çekilmez, bağışıklık korunur; Yemin/Hatıra/6 rezonans tavanları.
- [ ] Her ekol en az bir önceden tanımlı içerik senaryosunda ilk 3; ölçüm yapay sıralamaya zorlanmaz.

- [ ] 250 ms server tick zamanlama, halka yakalama/CD, çatlak hedef başı 2 vuruş, Kıskaç açısı/bağışıklık, reaktif kombinasyonları.
- [ ] Yemin bozulma/yeniden tutma, iksir ve 60 sn istisnası; parti çıkışı/uzaklık, telegraph hasarı, tekrar Hatıra açma.

## Teslim

PR açıklamasında dosyalar, migration/deploy, çalıştırılan komut/sonuç ve açık canlı testler bulunur. Codex merge etmez. “Faz 5 tamam, Claude faz sonu review'ı bekliyor” yalnız uygulama tamamlandığında yazılır; review kabulü anlamına gelmez.
