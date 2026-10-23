# Görsel kaynakları

Oyuna giren her dış kaynaklı görselin kökeni burada tutulur.

| Dosya (`m2dev-client/assets/ETC/ymir work/ui/modern/`) | Kaynak | Not |
|---|---|---|
| `art/login_key.jpg` | Google Gemini ile üretildi (proje sahibinin Gemini Pro hesabı, 2026-10-21) | Giriş ekranı arka planı. İstem: sisli yeşim dağlar, uçurumda pagoda, sol taraf metin için sade. |
| `art/select_key.jpg` | Google Gemini, 2026-10-21 | Karakter seçme arka planı: tapınak terası, ortada boş taş platform. |
| `art/create_key.jpg` | Google Gemini, 2026-10-21 | Karakter oluşturma arka planı: talim avlusu. |
| `art/empire_key.jpg` | Google Gemini, 2026-10-21 | Krallık seçme arka planı: üç şehirli vadi manzarası. |
| `kingdom_a/b/c(_large).tga` | Google Gemini, 2026-10-21 | Krallık armaları: kırmızı ejderha (Shinsoo), altın şahin (Chunjo), mavi kaplan (Jinno); yuvarlak kesim `prepare_key_art.py`. |
| `stat_hth/int/str/dex.tga` | Google Gemini, 2026-10-21 | Stat ikonları (kalp, nilüfer, yumruk, tüy); tek sayfadan kesildi. |
| `menu_*_{default,hover,pressed}.tga` | Google Gemini, 2026-10-21 | Yan menü ikonları (pusula, rün taşı, sandık, parşömen, yıldız haritası, dişli, huni, sancak, terazi, şişe, zindan kapısı, görev parşömeni); üç sayfadan kesildi. |
| `minimap_frame.tga`, `hud_btn_*.tga`, `hud_base.tga`, `ui/game/taskbar/v3_*.tga` | Kendi çizimimiz (`tools/ui/generate_hud_parts.py`) | Mini harita halkası, yuvarlak HUD butonları ve görev çubuğu seti (sistem ve fare modu butonları, EXP küreleri, sohbet butonları); eski `.sub` tanımları bu görsellere yönlenir. |
| `ui/public/v3_parameter_slot_*.tga`, `ui/game/windows/v3_*.tga`, `ui/pattern/horizontalbar_*.tga`, `locale/*/ui/windows/v3_*.tga` | Kendi çizimimiz (`tools/ui/retheme_sprites.py`) | Değer kutuları, yüz çerçevesi, +/- butonları, başlık çubuğu, karakter penceresi etiketleri ve sekmeleri (TR/EN, Nunito Sans); eski `.sub` tanımları bu görsellere yönlenir. |
| `select_circle.tga` | Google Gemini, 2026-10-21 | Karakterin altındaki büyü dairesi; siyah zemin parlaklıktan saydamlığa çevrildi. |
| `locale/*/ui/select/class_*.tga`, `kingdom_card_glow.tga` | Kendi çizimimiz (`tools/ui/generate_intro_marks.py`) | Sınıf adı başlıkları (Philosopher) ve krallık kartı vurgusu. |
| `art/region_valley.jpg` | Google Gemini, 2026-10-21 | Yükleme afişi: pirinç teraslı vadi köyü. |
| `art/region_desert.jpg` | Google Gemini, 2026-10-21 | Yükleme afişi: kızıl kanyon ve taş kapı. |
| `art/region_snow.jpg` | Google Gemini, 2026-10-21 | Yükleme afişi: donmuş şelale ve fenerli tapınak. |
| `art/region_volcano.jpg` | Google Gemini, 2026-10-21 | Yükleme afişi: lav nehirleri ve yıkık tapınak. |
| `rokin2_logo.tga` | Kendi çizimimiz (`tools/ui/generate_brand_logo.py`) | Philosopher (OFL) harfi. |
| `hud_vitals_*.tga`, `hud_energy_*.tga` | Kendi çizimimiz (`tools/ui/generate_hud_parts.py`) | Sol alt HP/SP bloğu, item mall madalyonu, enerji kristali tacı. |
| `icon/icon/item/300001-300103.tga` (`assets/icon`) | Google Gemini (Nano Banana), 2026-10-23 | Rün ikonları: pirinç kenarlı koyu taş disk üstünde oyulmuş simge, siyah zemin. Üç 2×2 sayfadan (`runes_a/b/c`) `tools/emblem/prepare_rune_icons.py` ile 32 px kesildi. |

İstemlerde başka oyunların karakter, logo veya tarzı istenmedi; görsellerde yazı, logo ve karakter yoktur.
Kaynak dosyalar depoya girmez (`C:\m2wt\gemini_art`); oyundaki kopyalar `tools/ui/prepare_key_art.py` ile üretilir.
Fontlar: Nunito Sans ve Philosopher, SIL Open Font License (`m2dev-client/fonts`).
