# FAZ 1 — ilerleme ve doğrulama

Branch: `codex/phase-1-teknik-borc`; [taslak PR #2](https://github.com/CeyhunOzcorapsiz/M2DEV/pull/2).
FAZ 0 iş birliği PR'ı henüz merge edilmediği
için bu branch onun üstünden ilerler. PR taslak kalır; Codex merge etmez.
Kullanıcının isteğiyle Claude review geçici olarak ertelendi ve GitHub workflow'u
`disabled_manually` durumundadır. Bu kayıt FAZ 1'in tamamlandığı anlamına gelmez.

## 1-D: 300 seviye teknik temeli

- Sunucu `TMobTable::bLevel` artık `uint16_t`. Game ve DB aynı ortak tanımı kullanır;
  boot paketinde struct boyutu zaten doğrulanır. Mevcut karakter seviye paketleri
  16/32 bit olduğundan yeni CG/GC header gerekmez.
- İstemci ve DumpProto aynı `GameLib/MobProtoFormat.h` kaydını kullanır.
  DumpProto yeni `MMP2` dosyalarında 336 byte kayıt yazar. İstemci eski `MMPT`
  dosyalarındaki 335 byte kaydı, level alanını genişleterek okuyabilir.
  Skill level alanları 8 bit kalır. Yeni mob element alanı bu değişikliğe eklenmez;
  FAZ 10 içerik modeli belirlenirken ele alınacaktır.
- Proto yükleme, dosya/LZO başlığı, adet, açılmış uzunluk ve şifreli uzunluğu
  dekompresyon öncesinde kontrol eder; kesik dosya ve tekrarlanan vnum reddedilir.
  DumpProto `--verify-mob <dosya>` ile eski/yeni dosyaları doğrulayabilir ve başarısız
  doğrulamada sıfırdan farklı çıkış kodu döndürür. Şifreli LZO açılması da sınırları
  koruyan API'yi kullanır.
- EXP hesabındaki oyuncu seviyesi 255'e kırpılmaz. Delta indeksi 0–30 arasına
  alınır; EXP katsayı/bonus çarpımları 64 bit ara değerle hesaplanır ve 0–INT32_MAX
  arasına alınır. Normal bonusların mevcut tam sayı yuvarlama sırası korunur.
- Mevcut stat tavanı korunur: 125 seviyede toplam 372 puan. 125'in EXP adımlarında
  artık fazladan 3 puan verilmez; sıfırlama da aynı kuralı kullanır. 126–300 arasında
  level stat puanı eklenmez. Paragon puanları FAZ 3'ün ayrı sistemidir.

Migration eklenmedi. `001_level300.sql` karakter/log seviyelerini zaten genişletir;
mevcut `mob_proto.level` SMALLINT alanı 300'ü saklayabilir. Yeni bir sistem veya
feature flag eklenmez; mevcut seviye altyapısı düzeltilir.

### Yerel kanıt

- MSVC x64 Release `game` + `db`: geçti.
- `tools/tests/phase1` CTest: geçti. 255/256/300 ve 16 bit uç değerler, EXP taşması,
  stat tavanı, eski kayıt dönüşümünde sonraki alanların korunması ve bozuk başlıklar.
- DumpProto MSVC x64 Release: geçti.
- `check_dump_proto.py`: geçti. Gerçek araçla 255/256/300 metin → şifreli LZO → kayıt
  dönüşümü; kesik/bozuk dosyanın reddi; mevcut 17 `MMPT` locale proto dosyası.
  Geçersiz seviye metni de başarısız çıkış koduyla reddedilir ve mevcut proto korunur.
- `tools/ci/check_migrations.py --check-only`: mevcut 5 migration'ın numara/kopya
  kontrolü geçti. Bu komut SQL'i bir veritabanına uygulamaz.
- İstemci MSVC x64 Release `UserInterface`: geçti. Mevcut Python static library'de
  eksik PDB için LNK4099 uyarıları vardır; link başarıyla `Metin2_Release.exe` üretti.
- Linux game/db + MariaDB'de baseline ve 5 migration: [CI 37513617102](https://github.com/CeyhunOzcorapsiz/M2DEV/actions/runs/37513617102)
  `0ed37530` kaynak revizyonunda geçti. Sonraki teslim ekleri yalnızca proto
  doğrulama aracında satır geçerliliği/hata kodu, LFS kontrol aracı ve bu doğrulama kaydıdır;
  sunucu/migration kaynakları değişmez.

### Dağıtım ve kalan elle testler

1. Game ve DB'yi aynı revizyondan birlikte derleyip yeniden başlat.
2. Yeni istemciyi dağıt. Eski `MMPT` protoları yeni istemcide çalışmaya devam eder.
3. 256–300 mob seviyeleri için yeni DumpProto ile `share/conf/mob_proto.txt` ve
   ilgili `mob_names_*.txt` dosyalarından locale protolarını yeniden üret. Eski
   istemci `MMP2` okuyamaz; istemci/proto dağıtımını birlikte yap.
4. GM ile 255/256/300 mob ve karakterde EXP/hasar gösterimini, stat sıfırlamayı,
   relog/kanal geçişini ve `_start_server.bat`/syserr kontrolünü tamamla.

Oyun içi elle testler ve sunucu açılış testi henüz yapılmadı. Derlenen binary'ler
bu aşamada canlı sunucu/istemci dosyalarının üzerine kopyalanmadı.

## 1-LFS: dağıtım politikası

Yeni revizyonlarda tüm `*.lib`, `*.pdf` ve `m2dev-client/Metin2.exe` Git LFS kullanır.
Eski commit'ler yeniden yazılmaz. Gerekli istemci kütüphaneleri `git lfs pull` ile
alınır; Linux CI `lfs: false` ile yalnızca kaynaklardan game/db derlemeyi sürdürür.
Metin2.exe'nin içeriği güncellenmedi; bu değişiklik onun saklanma biçimini değiştirir.

İstemci temiz checkout'unda `**/build/` tarafından dışlanan zstd CMake kaynakları
da `.gitignore` istisnasıyla version control'e eklenir. Bunlar generated build
çıktısı değil, vendor sürümünün 18 CMake kaynak dosyasıdır.

Remote'a 10 yeni LFS nesnesi (68 MB) yüklendi; daha önce LFS'te olan Python library
korundu. Yerel `git lfs fsck --objects` geçti. `check_lfs_clone.py` ayrı, boş LFS
cache'i olan temiz sparse clone'da 11 nesneyi remote'dan indirip SHA256 kontrolü
yaptı: 11/11 geçti (172.540.688 byte). İlk indirme beş dakikalık sınırı aştığı için
aynı temiz clone'da tamamlandı; kontrol aracı indirme sınırını 15 dakikaya çıkarır
ve `--resume-clone` destekler. Tam-repo fsck sparse clone'daki normal Git bloblarının
eksikliğinde çalışmadığından, sparse test doğrudan her LFS OID'sinin SHA256 değerini
kontrol eder; tam çalışma kopyasında `git lfs fsck --objects` ayrıca geçmiştir.

## Bekleyen FAZ 1 işleri

- 1-B: Offline shop DB core/async, vnum araması, süre dolumu, yarış/hata telafisi.
- 1-C: Battle pass v2 CG/GC, ilerleme hook'ları ve tekrar ödül koruması.
- 1-E: Ortak reroll kuralları, aktif oyuncu pulse'ları, Alternative Arts ayarı.
- FAZ 1 bütünleşik oyun testleri. Claude review, kullanıcının isteğiyle en sona ertelendi.
