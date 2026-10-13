# Kişiselleştirilmiş isabet efektleri (Revizyon 09, K19 1. dilim)

Flag: `ENABLE_COMBAT_VFX`, yalnız istemcide, varsayılan **OFF**. Sunucu ve paket değişmez (K19 §6).

## Ne yapar

Kendi vuruşun isabet ettiğinde hedefin üzerinde 4 katmana kadar efekt oluşur. Katmanlar `locale/common/vfx_profile.txt` tablosundan seçilir; kodda hiçbir efekt yolu sabit yazılı değildir.

| Katman | Kim belirler | Kaynak |
|---|---|---|
| **Temel** | Alt sınıf (8) | Ana karakterin sınıfı ve beceri grubu |
| **İmza** | Takılı çekirdeğin ekolü (16) | Son `GC::EMBLEM_STATE` paketi |
| **Damga** | Son 1,5 sn'de kullanılan becerideki damgaların baskın ailesi: Güç, Ritim, Alan, Odak (K12) | Son `GC::SKILL_MARK` bilgisi |
| **Kritik vurgusu** | Hasar paketindeki kritik bayrağı | Hasar paketi |

Böylece efekte bakan oyuncu sınıfı, ekolü ve damgayı ayırt edebilir: örneğin Kızıl Tempo'da kızıl alev, Fırtına Yükü'nde elektrik, Ritim damgasında ikinci bir kıvılcım.

## Bütçe (K19 §5)

- Aynı hedefe 150 ms içinde en fazla bir katmanlı patlama.
- Saniyede en fazla 12 patlama. İsabet başına katman sayısı en fazla 4'tür.
- Yalnız kendi vuruşların katman alır. Diğer oyuncuların efektleri değişmez, bu yüzden kalabalıkta ek yük oluşmaz.
- Boss telegraph'ı ve oyunun kendi efektleri etkilenmez.

## Asset

- Yalnız oyunun mevcut efektleri kullanılır (GFX-05): vuruş efektleri ve sınıfların kendi beceri `blow` efektleri.
- Tablodaki 29 yolun hepsinin asset'lerde var olduğu doğrulandı.
- Yeniden renklendirme, yeni parçacıklar, hit-stop, kamera sarsıntısı, hasar sayısı birleştirme ve görünüm stilleri sonraki dilimlerde gelecek.

## Henüz yok

- Başka oyuncuların ekol ve damga bilgisinin yayını; Tam / Sade / Kapalı ayarı.
- Durum vurgusu: ekol zirvesi ve yemin ışığı.
- K19 kabul ölçütleri: 8 alt sınıf × 2 ekol karşılaştırma görüntüsü, kalabalık ve boss sahnesi okunabilirlik kontrolü, önce/sonra FPS tablosu. Bunlar **oyun içinde yapılmalı; çalıştırılmadı**.

## Açık canlı testler

- [ ] Her alt sınıfta temel katman farklı görünmeli. Çekirdek takınca imza katmanı eklenmeli, damgalı beceriden sonra damga katmanı görünmeli, kritikte vurgu çıkmalı.
- [ ] Hızlı vuruşta efekt yağmuru olmamalı (150 ms ve saniyede 12 sınırı).
- [ ] Flag kapalıyken görünüm aynı kalmalı.
