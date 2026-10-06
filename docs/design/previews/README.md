# Tasarım önizlemeleri

`inventory-textures-ui01.png`: Figma dosyası `XLMblh1xwk7IUgPO9gUxTm`, node `6:2`,
2026-10-07 PNG export, 640×334. Kodun ürettiği slot/ekipman/sekme dokularının
geometrisini ve mevcut token renklerini gösterir. Kapatma X işareti gerçek TGA'da
bulunur; tabloda yalnız zemin rengi gösterilir. Oyun ekran görüntüsü değildir.

Native texture kaynağı `tools/ui/generate_inventory_assets.py`; native font Tahoma 12.
Bu tabloda Inter sadece açıklama fontudur. Nesne kayıtları `../figma-state.json` içindedir.

`hud-textures-ui02.png`: aynı Figma dosyası node `7:8`, 2026-10-07, 660×295 PNG.
HUD zemin/HP/SP/ST renk ve doku ölçülerinin referans tablosudur; canlı oyun ekranı
değildir. Native kaynak `tools/ui/generate_hud_assets.py`; Figma'da üç gauge semantic
renk değişkeni primitive değerlere alias ile bağlıdır.
