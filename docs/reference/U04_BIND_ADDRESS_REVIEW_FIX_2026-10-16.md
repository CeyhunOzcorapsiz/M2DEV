# U04 — dinleme / ilan adresi ayrımı: a831204d review düzeltmesi

Dal: `codex/u04-pc-scene`; taban `a831204d`. **[KRİTİK], Claude yerel review bekliyor.**
Önceki socket düzeltmesi oyun sunucusunun ilan adresini dinleme adresi olarak
kullanmasına yol açıyordu. Bu hata kabul edildi; önceki teslim onaylanmış sayılmaz.
Mühür/protokol/hücre ve test DB ayrımı kapsamı değiştirilmedi.

## Davranış

| Ayar | Görevi | Varsayılan |
|---|---|---|
| `BIND_IP` | Auth/game istemci ve P2P soketlerinin yerel dinleme arayüzü | Yok, boş veya `0`: INADDR_ANY (`0.0.0.0`) |
| `PUBLIC_IP` | İstemci/DB'ye ilan edilen oyun adresi | Mevcut otomatik IP bulma; mevcut `-I` seçeneği de ilan adresini ayarlar |

İki ayar bağımsızdır. Paylaşılan `conf/game.txt` içinde veya her çekirdeğin
`CONFIG` dosyasında kullanılabilir; çekirdek CONFIG'i paylaşılan değeri ezer.
`BIND_IP` artık `g_szPublicIP` yazmaz. `main.cpp` hem oyun hem P2P dinlemesini
yalnız `g_szBindIP` ile açar. İlan paketleri `g_szPublicIP` kullanmaya devam eder.
Somut ve geçersiz bir dinleme adresi wildcard'a düşmez; soket açılamaz.
DB core'un kendi `conf/db.txt` `BIND_IP` ayarı ve loopback varsayılanı korunur.

Normal yerel kurulumda hiçbir IP ayarı eklemek gerekmez. Dış adresi ayrı olan
bir kurulumda örnek (dokümantasyon IP'si; gerçek uç nokta değildir):

```text
BIND_IP: 0
PUBLIC_IP: 203.0.113.31
```

İzole test kurulumu iki değeri de açıkça yazar:

```text
BIND_IP: 127.0.0.1
PUBLIC_IP: 127.0.0.1
```

Önceden `BIND_IP` ile yalnız dış adres ilan ediliyorsa bu amaç artık
`PUBLIC_IP` satırına taşınmalıdır. Yerel arayüz olmayan NAT IP'si BIND_IP değildir.
Mevcut asıl CONFIG dosyaları ve `_oyna.bat` değiştirilmedi.

## Çalıştırılan testler

### Normal CONFIG, localhost üzerinden gerçek Windows oyuncusu

- Kurulu sunucunun auth ve channel1/core1 `CONFIG` dosyaları **byte olarak aynı**
  kopyalarla kullanıldı: auth `11000`, game `11011`, P2P `12000/12011` ve normal
  tam `MAP_ALLOW` listesi. Bu dosyalarda veya paylaşılan oyun config'inde
  BIND_IP/PUBLIC_IP override'ı yoktu. DB bağlantı portu normal `9000` idi.
- Test verisini korumak için SQL bağlantıları ayrı, kimliği doğrulanmış
  **3307 test instance'ına** yönlendirildi. Asıl 3306'ya fixture yazılmadı.
  Test runtime'ının içerik kopyası kullanıldı; asıl kurulumun executable'ları
  bu inceleme öncesinde değiştirilmedi.
- Otomatik ilan adresi **192.168.1.203** kaldı. Dört auth/game/P2P soketi
  **0.0.0.0** üzerinde, DB core ise **127.0.0.1:9000** üzerinde dinledi.
- Gerçek Windows Unity player, iki bağımsız şifreli oturumla
  **127.0.0.1:11000 → 127.0.0.1:11011** giriş/seçim/harita akışını geçti.
- Run: `da8e0055a3942c17fa8271f6`, UTC `2026-10-16T15:45:18.6509896Z`.
  Aktör VID `64725`, gözlemci `64724`, PvE hedef `11963`; sunucudan yayınlanan
  dört MOVE/WAIT adımı ve **85** pozitif hedef hasarı doğrulandı.
- Yalnız test DB'sinde yeni 32/33 hesapları oluşturuldu; sonunda BLOCK doğrulandı.
  Bu denemede mühür/loot/relog yeniden çalıştırılmadı (`fullSystems=false`).
- Bu, gerçek sunucuya programmatik Windows Unity giriş testidir. Masaüstü
  eski C++ istemcide kullanıcıyla elle giriş ve `_oyna.bat` açılış UI'ı ayrıca
  yapılmadı; bu sonucu o testler yapılmış gibi raporlamıyoruz.

### Yerel olmayan ilan adresi

İlan adresi `203.0.113.31`, dinleme `127.0.0.1` ile gerçek game/auth/db açıldı.
`19000/21000/21011/22000/22011` soketlerinin tamamı loopback'teydi. Game logu:

```text
MapLocation::Insert : 41 203.0.113.31 21011
```

Bu, makinede yerel arayüz olmayan ilan adresinin bind edilmediğini ve DB'ye
aynı ilan adresinin gönderildiğini doğrular. Gerçek bulut dağıtımı veya NAT
üzerinden dış istemci erişim testi değildir; dış IP'ye bağlantı başlatılmadı.

### İzole profil ve regresyonlar

- Son loopback profilinde gerçek .NET TCP teşhis aracı auth → karakter → InGame
  akışını geçti; VID `2958`, sunucu saati eşitlendi. Bu ayrıca bir Unity
  render testi değildir. Yeni test hesabı 34 sonunda BLOCK doğrulandı.
- Gerçek üretim `libthecore/socket.cpp` dosyasını derleyen yeni C++ testi:
  null, boş, `0`, `0.0.0.0` wildcard; somut loopback; hepsine localhost TCP
  bağlantısı; geçersiz adresin reddi. Kopya bir socket uygulaması kullanılmaz.
  Testin tek sahte bağımlılığı log çıktısıdır.
- CTest `socket_bind_addresses`: geçti. İlk test derlemesindeki MSVC
  `__VA_OPT__` hatası test hedefine `/Zc:preprocessor` eklenerek düzeltildi.
- Python runtime/DB/kanıt testleri: **17 geçti**. İzole runtime hazırlanırken
  eski BIND_IP/PUBLIC_IP kayıtlarının tekrarlanmadan değiştirilmesi de sınandı.
- MSVC game + db: geçti; build logunda derleme hatası/uyarısı yok.
- .NET canlı teşhis aracı derlemesi: 0 hata/uyarı. Üretim native DLL kullanıldı.
- Linux derlemesi ve gerçek bulut/NAT erişimi çalıştırılmadı; Actions/push/PR yok.
- Son kontrolde 3306'da hesap/karakter sayıları 24/24 ve 1/2/23/24 durumları
  değişmedi. Kanıtlar alındıktan sonra yalnız PID + exe yolu doğrulanan test
  game/auth/db süreçleri kapatıldı; MariaDB instance'ları korundu.
- Normal tam harita açılışında mevcut 49/55 saniyelik boot gecikmesi loglandı;
  DB'nin boş GM tabloları/varsayılan TABLE_POSTFIX logları devam ediyor.
  Tüm çalışma zamanı logları hatasız ilan edilmiyor.

Test komutu (depo kökü, SQL yine yalnız ayrı test instance'ıdır):

```powershell
python tools/unity/live_fixture.py --pair --auth-port 11000 --game-port 11011 -- build/unity-pc/Rokin2.exe --rokin-live -screen-fullscreen 0 -screen-width 1280 -screen-height 720
```

Socket regresyonu:

```powershell
cmake -S tools/tests/socket_bind -B build/socket-bind-tests -A x64
cmake --build build/socket-bind-tests --config Release
ctest --test-dir build/socket-bind-tests -C Release --output-on-failure
```

Kanıt özeti `U04_BIND_ADDRESS_REVIEW_FIX_2026-10-16.json`; ham sonuç/loglar
`build/unity-live/` altında. Önceki mühür/loot/relog kaydı tarihsel kanıt olarak
durur; oradaki socket davranışı bu review düzeltmesiyle değiştirilmiştir.
U04 faz sonu ve gerçek içerik/animasyon/VFX/Android/WebGL kapıları hâlâ açıktır.
