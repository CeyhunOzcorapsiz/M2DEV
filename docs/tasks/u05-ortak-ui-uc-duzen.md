# U05: Ortak UI ve Üç Düzen (Canlı Başlangıç Seçimi, Profil ve Erişilebilirlik)

Güncel teslim sınırı: bu PR **veri/yerleşim/profil altyapısıdır**. Canvas/UI Toolkit
render adaptörü, sahne ve gerçek dokunmatik kontroller henüz uygulanmış değildir.
Unity Editor ve gerçek cihazda canlı seçim doğrulanmadı; aşağıdaki görsel tarifler
hedef davranıştır. UI canlı kabul kapısı açık kalır. Sabit örnek EXP kaldırıldı.

15 Ekim review düzeltmesi: birleşmiş #82 üzerinden rebase; .NET Standard 2.1 uyumlu
profil JSON'u; Linux native cipher/.NET/geçit CI adımları; web IP/kanal kapıları
`UNITY_WEB_RELEASE_GATES.md` içinde. 27 .NET testi yerelde geçti.

## 1. Görev Özeti ve Hedefler

`docs/UNITY_PVE_PLAN.md` Bölüm 6 ve 9 kapsamında tanımlanan, Rokin2 Unity hedef istemcisinin çok platformlu arayüz mimarisidir.

Oyuncuya üç farklı başlangıç düzeni sunulur:
1. **Klasik (Classic):** Metin2 alışkanlığına sadık alt merkez HUD, HP/SP/Stamina barları, exp göstergeleri, skill ve iksir slotları, mini butonlar.
2. **Sade (Clean / Action):** Ekran ortasını tamamen savaşa ve boss tehlike işaretlerine bırakan minimal çerçeveler, sol alt küreler, sağ alt aksiyon halkası.
3. **Dokunmatik (Touch / Mobile):** Telefon ve tablet ergonomisine uygun başparmak bölgeleri (sol sanal joystick, sağ 90dp ana saldırı + radyal skill çarkı), çentik ve ekran yuvarlatmaları için dinamik safe-area insets.

Bu düzenler üç ayrı oyun mantığı veya üç ayrı uygulama **değildir**: tek bir ortak veri/eylem katmanı (`HUDController`, `GameEngine`) üzerinde çalışırlar. Düzen veya tema değiştiğinde seçili hedef, HP/SP, DPS, envanter veya sunucu durumu **asla sıfırlanmaz veya kaybolmaz**.

---

## 2. Mimari ve Bileşenler

### 2.1 Tema ve Erişilebilirlik Sistemi (`UITheme.cs`)
- **Renk Körlüğü Paletleri:** `None`, `Protanopia` (Kırmızı-zayıf: canlı turuncu/macenta), `Deuteranopia` (Yeşil-zayıf: cerulean mavi/altın), `Tritanopia` (Mavi-zayıf: teal/kızıl).
- **Yüksek Kontrast Modu:** Düşük görüşlü kullanıcılar için kalın kenarlıklar, saf siyah arkaplan ve parlak birincil/ikincil metinler.
- **Dinamik Saydamlık:** Opaklık %40 - %100 aralığında ayarlanabilir.

### 2.2 Kalıcı Profil Yönetimi (`UIProfile.cs`, `UIProfileManager.cs`)
- **Sürümlenmiş Profil:** `Version = 1` ile geriye uyumluluk.
- **Hata Toleransı (Resilience):** Boş, bozuk veya geçersiz JSON dosyalarında sistem çökmek yerine güvenli varsayılan profile (`ResetToDefaults()`) döner.
- **Sınır Denetimi (Clamping):** `UIScale` (0.75x - 1.5x) ve `Opacity` (0.4 - 1.0) güvenli aralıkta sınırlandırılır.
- **Güvenlik Kuralı:** Profil dosyaları (`ui_profile.json`) asla kullanıcı parolası, token veya hassas auth verisi saklamaz (unit test ile doğrulanmıştır).

### 2.3 Canlı Önizlemeli Seçici (`LayoutSelectorController.cs`)
- **Platform Algılama Heuristiği:**
  - Mobil cihazlar -> `TouchMobile` önerisi
  - Masaüstü cihazlar -> `Classic` önerisi
  - Web tarayıcıları -> `Clean` önerisi
- Seçim anında canlı önizleme güncellenir; oyuncu dilediği düzeni seçip onaylayabilir veya Ayarlar menüsünden istediği zaman değiştirebilir.

### 2.4 Düzen Görünümleri (`IHUDView`)
- `ClassicHUDView`: 800x70 alt merkez bar yerleşimi.
- `CleanHUDView`: Sol alt küreler, sağ alt aksiyon butonları, üst merkez hedef barı.
- `TouchHUDView`: 160dp joystick alanı, 90dp birincil vuruş butonu, `SafeAreaLeft/Right/Top/Bottom` dinamik marjin eklemeleri.

---

## 3. Test ve Doğrulama Kanıtı

### 3.1 C# Unit Testleri (`tools/tests/unity_protocol/UIProfileTests.cs`)
```text
dotnet test tools/tests/unity_protocol/Rokin2.Protocol.Tests.csproj
Başarılı!  - Başarısız: 0, Başarılı: 19, Atlanan: 0, Toplam: 19, Süre: 141 ms
```

Eklenen 8 yeni test:
1. `UIProfileManager_DefaultProfile_HasCorrectDefaults`: Varsayılan değerlerin standartlara uygunluğu.
2. `UIProfileManager_SerializationRoundtrip`: Tüm alanların JSON serileştirme ve geri yükleme doğrulaması.
3. `UIProfileManager_CorruptOrEmptyJson_RecoversSafelyWithoutCrashing`: Bozuk ve boş dosyalarda çökmeme ve güvenli geri dönüş doğrulaması.
4. `UITheme_ColorblindModes_GeneratesAccessiblePalette`: Renk körlüğü paletlerinin doğru tonlara dönüştüğü.
5. `UIRoot_LayoutSwitching_PreservesHUDStateAndControllers`: Klasik -> Sade -> Dokunmatik geçişinde HP/SP/Hedef/DPS verisinin %100 korunduğu.
6. `TouchHUDView_AppliesSafeAreaInsetsToThumbZones`: Safe area piksel eklemelerinin başparmak bölgelerine doğru yansıdığı.
7. `LayoutSelectorController_RecommendsPlatformAppropriateLayout`: Platform önerilerinin ve seçim onayının doğrulanması.
8. `UIProfile_SecurityRule_NeverContainsSensitivePasswordOrTokenData`: Profil çıktısında parola ve gizli anahtar bulunmadığı güvencesi.

### 3.2 C++ Wire Uyumluluğu
Önceki fazda eklenen `unity_wire_tests.exe` (18 static assert) ve Linux CI derlemesi bu PR üzerinde de korunmaktadır.
