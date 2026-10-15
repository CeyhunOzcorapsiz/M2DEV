# U06: Grafik, Animasyon ve Efekt Ayar Matrisi

Güncel teslim sınırı: ayar veri modeli ve kalıcılık altyapısı. Renderer/AudioMixer/kamera uygulayıcısı henüz bağlı değildir; gerçek Unity sahnesinde grafik/ses değişikliği doğrulanmadı. Aşağıdaki motor etkileri hedef davranıştır, canlı kabul değildir. Birleşmiş güvenli ağ katmanı üzerine taşındı; .NET Standard 2.1 profil uyumu korundu.

## 1. Görev Özeti ve Kapsam

`docs/UNITY_PVE_PLAN.md` Bölüm 7 ve 9 ilkelerine dayalı olarak geliştirilen, Rokin2 Unity istemcisinin grafik, görsel efekt ve ses ayar matrisidir.

Temel tasarım ilkeleri:
1. **Sahte Ayar Yoktur:** Her kontrol doğrulanmış bir profil alanına (`GraphicsSettings`, `AudioSettings`) bağlanır; geçerli olmayan değerler güvenli sınırlara çekilir (clamping).
2. **Kritik Boss Görseli Asla Kırpılmaz (Telegraph Invariant):** VFX bütçesi ne kadar kısılırsa kısılsın (`Minimal` modda dahi), boss tehlike işaretleri (kırmızı daireler, koni alanları, meteor düşüş noktaları) **asla filtrelenmez veya gizlenmez**.
3. **Görsel/Mantık Ayrımı:** Kamera sarsıntısı ve vuruş duraksaması (hit-stop) salt görsel his katmanıdır; sunucu tarafındaki saldırı zamanlaması, animasyon süresi veya vuruş aralıklarını değiştirmez.
4. **Bağımsız Ses Kanalları:** Ana ses, müzik, ortam/efekt (SFX), seslendirme ve arayüz (UI) kanalları birbirinden bağımsız desibel/yüzde oranlarıyla kontrol edilir.
5. **Hata Toleransı (Resilience):** Bozuk veya bozulmuş ayar dosyalarında sistem temiz varsayılanlara döner; oyunun açılışını engellemez.

---

## 2. Ayar Matrisi ve Davranış Tablosu

| Ayar | Veri Tipi / Seçenekler | Varsayılan | Sınırlar / Kural |
|---|---|---|---|
| **RenderScale** | float (`0.5` - `1.5`) | `1.0` | 0.5x - 1.5x arası sınırlandırılır. |
| **Shadows** | `Off`, `Low`, `Medium`, `High` | `Medium` | Gölge kaskadı ve filtreleme kalitesi. |
| **ShadowDistance** | float (`20.0m` - `150.0m`) | `60.0m` | Çizim mesafesi aşımında culling uygulanır. |
| **Textures** | `Full`, `Half`, `Quarter` | `Full` | Mipmap streaming bütçesi. |
| **VFXBudget** | `Minimal`, `PartyOnly`, `All` | `All` | Minimal'de yalnızca yerel oyuncu + boss telgrafları; Party'de parti + boss telgrafları. |
| **TargetFPS** | `30`, `60`, `120`, `0` (Sınırsız) | `60` | Geçersiz değerler güvenli 60 FPS'e döner. |
| **VSync** | bool (`true` / `false`) | `false` | Dikey senkronizasyon kilidi. |
| **AntiAliasing** | `None`, `FXAA`, `SMAA` | `FXAA` | Post-process kenar yumuşatma. |
| **CameraShake** | bool (`true` / `false`) | `true` | Azaltılmış hareket isteyenler için kapatılabilir. |
| **HitStop** | bool (`true` / `false`) | `true` | Vuruş darbe hissi mikro-duraksaması. |
| **DamageNumbers** | `Full`, `Compact`, `Off` | `Full` | Hasar sayısı yoğunluğu ve kümeleme modu. |
| **MasterVolume** | int (`0` - `100`) | `80` | Ana mikser seviyesi. |
| **MusicVolume** | int (`0` - `100`) | `60` | Arkaplan zindan ve harita müzikleri. |
| **SFXVolume** | int (`0` - `100`) | `75` | Savaş, vuruş ve yetenek sesleri. |
| **VoiceVolume** | int (`0` - `100`) | `80` | Karakter bağırma ve NPC replikleri. |
| **UIVolume** | int (`0` - `100`) | `70` | Envanter, buton ve bildirim sesleri. |
| **MuteInBackground**| bool (`true` / `false`) | `true` | Pencere odakta değilken sesi kesme. |

---

## 3. Test ve Doğrulama Kanıtı

### 3.1 C# Unit Testleri (`tools/tests/unity_protocol/GraphicsSettingsTests.cs`)
```text
dotnet test tools/tests/unity_protocol/Rokin2.Protocol.Tests.csproj
Başarılı!  - Başarısız: 0, Başarılı: 25, Atlanan: 0, Toplam: 25, Süre: 114 ms
```

Eklenen 6 yeni birim test:
1. `GraphicsSettings_DefaultValues_AdhereToSpecification`: Standart varsayılanların doğrulanması.
2. `AudioSettings_DefaultValues_AdhereToSpecification`: Ses kanalları varsayılan değerlerinin doğrulanması.
3. `SettingsProfileManager_SerializationRoundtrip`: Tüm grafik ve ses ayarlarının kayıpsız JSON serileştirme döngüsü.
4. `SettingsProfileManager_CorruptOrEmptyJson_RecoversCleanDefaults`: Bozuk JSON veya sınır dışı değerlerin (ör. FPS 999 -> 60, scale 5.0 -> 1.5, volume 250 -> 100) güvenli sınırlara çekilmesi.
5. `VFXBudget_BossTelegraphInvariant_NeverFiltered`: Boss tehlike alanlarının Minimal modda dahi hiçbir zaman filtrelenmediğinin mantıksal kanıtı.
6. `SettingsProfileManager_EventDispatch_NotifiesSubscribers`: Dinamik ayar değişiminde olay abonelerine bildirim iletimi.
