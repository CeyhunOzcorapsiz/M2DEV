import uiScriptLocale

def T(key, fallback):
	return getattr(uiScriptLocale, key, fallback)

if "SCREEN_WIDTH" not in globals():
	SCREEN_WIDTH = 1024
if "SCREEN_HEIGHT" not in globals():
	SCREEN_HEIGHT = 768

ROOT_PATH = "d:/ymir work/ui/public/"
MODERN_UI = "d:/ymir work/ui/modern/"
LOCALE_PATH = uiScriptLocale.EMPIRE_PATH
MODERN = "d:/ymir work/ui/modern/"

# Color Tokens
COLOR_PANEL   = 0xD80F1715
COLOR_RAISED  = 0xFF1D2B27
COLOR_ACCENT  = 0xFFC9A45C
COLOR_TEXT    = 0xFFEEF2EC
COLOR_MUTED   = 0xFF7D8A84
COLOR_BORDER  = 0xFF2B3B36
COLOR_LINE    = 0xFF34483F

CARD_W = 250
CARD_H = 390
CARD_GAP = 24
TOTAL_W = CARD_W * 3 + CARD_GAP * 2
START_X = (SCREEN_WIDTH - TOTAL_W) // 2
CARD_Y = max(68, (SCREEN_HEIGHT - CARD_H - 120) // 2)

LORE_W = TOTAL_W
LORE_H = 112   # five lines of a lore page
LORE_X = START_X
LORE_Y = CARD_Y + CARD_H + 12

window = {
	"name" : "SelectEmpireWindow",

	"x" : 0,
	"y" : 0,

	"width" : SCREEN_WIDTH,
	"height" : SCREEN_HEIGHT,

	"children" :
	(
		## Fullscreen Background & Overlay
		{
			"name" : "BackGround", "type" : "expanded_image", "x" : 0, "y" : 0,
			"x_scale" : float(SCREEN_WIDTH) / 1024.0, "y_scale" : float(SCREEN_HEIGHT) / 768.0,
			"image" : "d:/ymir work/ui/intro/select/select.sub",
		},
		{
			"name" : "Alpha", "type" : "expanded_image", "x" : 0, "y" : 0,
			"x_scale" : float(SCREEN_WIDTH) / 100.0, "y_scale" : float(SCREEN_HEIGHT) / 69.0,
			"image" : "d:/ymir work/ui/intro/select/background_alpha.sub",
		},

		## Top Header Banner
		{
			"name" : "TopHeaderBar", "type" : "bar", "x" : 0, "y" : 0, "width" : SCREEN_WIDTH, "height" : 54,
			"color" : 0xC00F1715,
			"children" :
			(
				{"name" : "HeaderTitle", "type" : "text", "x" : SCREEN_WIDTH // 2, "y" : 10, "text" : T("EMPIRE_V3_TITLE", "KRALLIK SEÇİMİ"), "text_horizontal_align" : "center", "color" : COLOR_ACCENT},
				{"name" : "HeaderSubtitle", "type" : "text", "x" : SCREEN_WIDTH // 2, "y" : 30, "text" : T("EMPIRE_V3_SUBTITLE", "Sadakatini sunacağın krallığı seç. Her krallığın kendi tarihi ve felsefesi vardır."), "text_horizontal_align" : "center", "color" : COLOR_MUTED},
				{"name" : "HeaderBorder", "type" : "line", "x" : 0, "y" : 53, "width" : SCREEN_WIDTH, "height" : 0, "color" : COLOR_BORDER},
			),
		},

		## ========================================================
		## CARD 1: SHINSOO (EMPIRE A - RED)
		## ========================================================
		{
			"name" : "Card_Shinsoo", "type" : "bar",
			"x" : START_X, "y" : CARD_Y,
			"width" : CARD_W, "height" : CARD_H,
			"color" : COLOR_PANEL,

			"children" :
			(
				## Outer Border & Color Strip
				{"name" : "shinsoo_top_strip", "type" : "bar", "x" : 0, "y" : 0, "width" : CARD_W, "height" : 4, "color" : 0xFFB5473F},
				{"name" : "shinsoo_border_top", "type" : "line", "x" : 0, "y" : 0, "width" : CARD_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "shinsoo_border_bot", "type" : "line", "x" : 0, "y" : CARD_H - 1, "width" : CARD_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "shinsoo_border_l", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : CARD_H, "color" : COLOR_BORDER},
				{"name" : "shinsoo_border_r", "type" : "line", "x" : CARD_W - 1, "y" : 0, "width" : 0, "height" : CARD_H, "color" : COLOR_BORDER},

				## Flag Box
				{
					"name" : "flag_box_a", "type" : "bar", "x" : 16, "y" : 14, "width" : CARD_W - 32, "height" : 120, "color" : COLOR_RAISED,
					"children" :
					(
						{
							"name" : "EmpireFlag_A", "type" : "expanded_image",
							"x" : 0, "y" : 0, "horizontal_align" : "center", "vertical_align" : "center", "x_scale" : 0.84, "y_scale" : 0.84,
							"image" : MODERN + "kingdom_a_large.tga"
						},
					),
				},

				## Title & Slogan
				{"name" : "shinsoo_name", "type" : "text", "x" : CARD_W // 2, "y" : 142, "text" : T("EMPIRE_V3_A_NAME", "Shinsoo Krallığı"), "text_horizontal_align" : "center", "color" : 0xFFE0857D},
				{"name" : "shinsoo_tagline", "type" : "text", "x" : CARD_W // 2, "y" : 162, "text" : T("EMPIRE_V3_A_TAG", "Ticaret, Refah & Savunma"), "text_horizontal_align" : "center", "color" : COLOR_MUTED},
				{"name" : "shinsoo_div", "type" : "line", "x" : 16, "y" : 180, "width" : CARD_W - 32, "height" : 0, "color" : COLOR_LINE},

				## Traits & Lore Summary
				{
					"name" : "shinsoo_traits_box", "type" : "bar", "x" : 16, "y" : 190, "width" : CARD_W - 32, "height" : 136, "color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "st1", "type" : "text", "x" : 10, "y" : 10, "text" : T("EMPIRE_V3_A_T1", "• Kıtanın güney ticaret kalbi"), "color" : COLOR_TEXT},
						{"name" : "st2", "type" : "text", "x" : 10, "y" : 34, "text" : T("EMPIRE_V3_A_T2", "• Güçlü savunma & zengin pazar"), "color" : COLOR_TEXT},
						{"name" : "st3", "type" : "text", "x" : 10, "y" : 58, "text" : T("EMPIRE_V3_A_T3", "• Tüccar ve sadık koruyucular"), "color" : COLOR_TEXT},
						{"name" : "st4", "type" : "text", "x" : 10, "y" : 82, "text" : T("EMPIRE_V3_A_T4", "• Lider: Yoon-Yoing"), "color" : COLOR_MUTED},
						{"name" : "st5", "type" : "text", "x" : 10, "y" : 106, "text" : T("EMPIRE_V3_A_T5", "• Renk: Kırmızı Ejderha"), "color" : 0xFFE0857D},
					),
				},

				## Card Select Button
				{
					"name" : "empire_card_button_1", "type" : "button",
					"x" : (CARD_W - 180) // 2, "y" : CARD_H - 46, "text" : T("EMPIRE_V3_A_PICK", "Shinsoo'yu Seç  [1]"), "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "system_180x25_secondary_default.tga",
					"over_image" : MODERN + "system_180x25_secondary_hover.tga",
					"down_image" : MODERN + "system_180x25_primary_default.tga",
				},

				## Click area & flag area bindings for engine
				{
					"name" : "EmpireArea_A", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : MODERN + "kingdom_card_glow.tga"
				},
				{
					"name" : "EmpireAreaFlag_A", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : MODERN + "blank.tga"
				},
			),
		},

		## ========================================================
		## CARD 2: CHUNJO (EMPIRE B - YELLOW)
		## ========================================================
		{
			"name" : "Card_Chunjo", "type" : "bar",
			"x" : START_X + CARD_W + CARD_GAP, "y" : CARD_Y,
			"width" : CARD_W, "height" : CARD_H,
			"color" : COLOR_PANEL,

			"children" :
			(
				## Outer Border & Color Strip
				{"name" : "chunjo_top_strip", "type" : "bar", "x" : 0, "y" : 0, "width" : CARD_W, "height" : 4, "color" : 0xFFF59F00},
				{"name" : "chunjo_border_top", "type" : "line", "x" : 0, "y" : 0, "width" : CARD_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "chunjo_border_bot", "type" : "line", "x" : 0, "y" : CARD_H - 1, "width" : CARD_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "chunjo_border_l", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : CARD_H, "color" : COLOR_BORDER},
				{"name" : "chunjo_border_r", "type" : "line", "x" : CARD_W - 1, "y" : 0, "width" : 0, "height" : CARD_H, "color" : COLOR_BORDER},

				## Flag Box
				{
					"name" : "flag_box_b", "type" : "bar", "x" : 16, "y" : 14, "width" : CARD_W - 32, "height" : 120, "color" : COLOR_RAISED,
					"children" :
					(
						{
							"name" : "EmpireFlag_B", "type" : "expanded_image",
							"x" : 0, "y" : 0, "horizontal_align" : "center", "vertical_align" : "center", "x_scale" : 0.84, "y_scale" : 0.84,
							"image" : MODERN + "kingdom_b_large.tga"
						},
					),
				},

				## Title & Slogan
				{"name" : "chunjo_name", "type" : "text", "x" : CARD_W // 2, "y" : 142, "text" : T("EMPIRE_V3_B_NAME", "Chunjo Krallığı"), "text_horizontal_align" : "center", "color" : 0xFFDDBB76},
				{"name" : "chunjo_tagline", "type" : "text", "x" : CARD_W // 2, "y" : 162, "text" : T("EMPIRE_V3_B_TAG", "Ruhani İnanç & Kadim Büyü"), "text_horizontal_align" : "center", "color" : COLOR_MUTED},
				{"name" : "chunjo_div", "type" : "line", "x" : 16, "y" : 180, "width" : CARD_W - 32, "height" : 0, "color" : COLOR_LINE},

				## Traits & Lore Summary
				{
					"name" : "chunjo_traits_box", "type" : "bar", "x" : 16, "y" : 190, "width" : CARD_W - 32, "height" : 136, "color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "ct1", "type" : "text", "x" : 10, "y" : 10, "text" : T("EMPIRE_V3_B_T1", "• Batı kıtasında ruhani liderlik"), "color" : COLOR_TEXT},
						{"name" : "ct2", "type" : "text", "x" : 10, "y" : 34, "text" : T("EMPIRE_V3_B_T2", "• Kadim büyü direnci ve bilgelik"), "color" : COLOR_TEXT},
						{"name" : "ct3", "type" : "text", "x" : 10, "y" : 58, "text" : T("EMPIRE_V3_B_T3", "• Mistik tapınaklar ve irade"), "color" : COLOR_TEXT},
						{"name" : "ct4", "type" : "text", "x" : 10, "y" : 82, "text" : T("EMPIRE_V3_B_T4", "• Lider: Yoon-Young"), "color" : COLOR_MUTED},
						{"name" : "ct5", "type" : "text", "x" : 10, "y" : 106, "text" : T("EMPIRE_V3_B_T5", "• Renk: Sarı Şahin"), "color" : 0xFFDDBB76},
					),
				},

				## Card Select Button
				{
					"name" : "empire_card_button_2", "type" : "button",
					"x" : (CARD_W - 180) // 2, "y" : CARD_H - 46, "text" : T("EMPIRE_V3_B_PICK", "Chunjo'yu Seç  [2]"), "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "system_180x25_secondary_default.tga",
					"over_image" : MODERN + "system_180x25_secondary_hover.tga",
					"down_image" : MODERN + "system_180x25_primary_default.tga",
				},

				## Click area & flag area bindings for engine
				{
					"name" : "EmpireArea_B", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : MODERN + "kingdom_card_glow.tga"
				},
				{
					"name" : "EmpireAreaFlag_B", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : MODERN + "blank.tga"
				},
			),
		},

		## ========================================================
		## CARD 3: JINNO (EMPIRE C - BLUE)
		## ========================================================
		{
			"name" : "Card_Jinno", "type" : "bar",
			"x" : START_X + (CARD_W + CARD_GAP) * 2, "y" : CARD_Y,
			"width" : CARD_W, "height" : CARD_H,
			"color" : COLOR_PANEL,

			"children" :
			(
				## Outer Border & Color Strip
				{"name" : "jinno_top_strip", "type" : "bar", "x" : 0, "y" : 0, "width" : CARD_W, "height" : 4, "color" : 0xFF228BE6},
				{"name" : "jinno_border_top", "type" : "line", "x" : 0, "y" : 0, "width" : CARD_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "jinno_border_bot", "type" : "line", "x" : 0, "y" : CARD_H - 1, "width" : CARD_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "jinno_border_l", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : CARD_H, "color" : COLOR_BORDER},
				{"name" : "jinno_border_r", "type" : "line", "x" : CARD_W - 1, "y" : 0, "width" : 0, "height" : CARD_H, "color" : COLOR_BORDER},

				## Flag Box
				{
					"name" : "flag_box_c", "type" : "bar", "x" : 16, "y" : 14, "width" : CARD_W - 32, "height" : 120, "color" : COLOR_RAISED,
					"children" :
					(
						{
							"name" : "EmpireFlag_C", "type" : "expanded_image",
							"x" : 0, "y" : 0, "horizontal_align" : "center", "vertical_align" : "center", "x_scale" : 0.84, "y_scale" : 0.84,
							"image" : MODERN + "kingdom_c_large.tga"
						},
					),
				},

				## Title & Slogan
				{"name" : "jinno_name", "type" : "text", "x" : CARD_W // 2, "y" : 142, "text" : T("EMPIRE_V3_C_NAME", "Jinno Krallığı"), "text_horizontal_align" : "center", "color" : 0xFF7FA9D6},
				{"name" : "jinno_tagline", "type" : "text", "x" : CARD_W // 2, "y" : 162, "text" : T("EMPIRE_V3_C_TAG", "Askeri Disiplin & Kudret"), "text_horizontal_align" : "center", "color" : COLOR_MUTED},
				{"name" : "jinno_div", "type" : "line", "x" : 16, "y" : 180, "width" : CARD_W - 32, "height" : 0, "color" : COLOR_LINE},

				## Traits & Lore Summary
				{
					"name" : "jinno_traits_box", "type" : "bar", "x" : 16, "y" : 190, "width" : CARD_W - 32, "height" : 136, "color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "jt1", "type" : "text", "x" : 10, "y" : 10, "text" : T("EMPIRE_V3_C_T1", "• Doğu kıtasında askeri nizam"), "color" : COLOR_TEXT},
						{"name" : "jt2", "type" : "text", "x" : 10, "y" : 34, "text" : T("EMPIRE_V3_C_T2", "• Sarsılmaz disiplin & fetih"), "color" : COLOR_TEXT},
						{"name" : "jt3", "type" : "text", "x" : 10, "y" : 58, "text" : T("EMPIRE_V3_C_T3", "• Kudretli generaller & ordular"), "color" : COLOR_TEXT},
						{"name" : "jt4", "type" : "text", "x" : 10, "y" : 82, "text" : T("EMPIRE_V3_C_T4", "• Lider: Ee-Ryoong"), "color" : COLOR_MUTED},
						{"name" : "jt5", "type" : "text", "x" : 10, "y" : 106, "text" : T("EMPIRE_V3_C_T5", "• Renk: Mavi Kaplan"), "color" : 0xFF7FA9D6},
					),
				},

				## Card Select Button
				{
					"name" : "empire_card_button_3", "type" : "button",
					"x" : (CARD_W - 180) // 2, "y" : CARD_H - 46, "text" : T("EMPIRE_V3_C_PICK", "Jinno'yu Seç  [3]"), "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "system_180x25_secondary_default.tga",
					"over_image" : MODERN + "system_180x25_secondary_hover.tga",
					"down_image" : MODERN + "system_180x25_primary_default.tga",
				},

				## Click area & flag area bindings for engine
				{
					"name" : "EmpireArea_C", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : MODERN + "kingdom_card_glow.tga"
				},
				{
					"name" : "EmpireAreaFlag_C", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : MODERN + "blank.tga"
				},
			),
		},

		## ========================================================
		## DETAILED LORE & BACKSTORY PANEL
		## ========================================================
		{
			"name" : "LorePanel", "type" : "bar",
			"x" : LORE_X, "y" : LORE_Y,
			"width" : LORE_W, "height" : LORE_H,
			"color" : COLOR_PANEL,

			"children" :
			(
				{"name" : "LP_Top", "type" : "line", "x" : 0, "y" : 0, "width" : LORE_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "LP_Bot", "type" : "line", "x" : 0, "y" : LORE_H - 1, "width" : LORE_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "LP_Left", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : LORE_H, "color" : COLOR_BORDER},
				{"name" : "LP_Right", "type" : "line", "x" : LORE_W - 1, "y" : 0, "width" : 0, "height" : LORE_H, "color" : COLOR_BORDER},

				## text_board for Metin2 event rendering
				{
					"name" : "text_board", "type" : "bar",
					"x" : 10, "y" : 6,
					"width" : LORE_W - 20, "height" : LORE_H - 12,
					"color" : 0xFF0A110F,

					"children" :
					(
						{
							"name" : "prev_text_button", "type" : "button",
							"x" : LORE_W - 20 - 100, "y" : LORE_H - 12 - 24, "text" : "<",
							"default_image" : MODERN_UI + "system_43x21_secondary_default.tga",
							"over_image" : MODERN_UI + "system_43x21_secondary_hover.tga",
							"down_image" : MODERN_UI + "system_43x21_primary_default.tga",
						},
						{
							"name" : "next_text_button", "type" : "button",
							"x" : LORE_W - 20 - 52, "y" : LORE_H - 12 - 24, "text" : ">",
							"default_image" : MODERN_UI + "system_43x21_secondary_default.tga",
							"over_image" : MODERN_UI + "system_43x21_secondary_hover.tga",
							"down_image" : MODERN_UI + "system_43x21_primary_default.tga",
						},
						{"name" : "right_line", "type" : "line", "x" : LORE_W - 21, "y" : 0, "width" : 0, "height" : LORE_H - 12, "color" : COLOR_BORDER},
						{"name" : "bottom_line", "type" : "line", "x" : 0, "y" : LORE_H - 13, "width" : LORE_W - 20, "height" : 0, "color" : COLOR_BORDER},
						{"name" : "left_line", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : LORE_H - 12, "color" : COLOR_BORDER},
						{"name" : "top_line", "type" : "line", "x" : 0, "y" : 0, "width" : LORE_W - 20, "height" : 0, "color" : COLOR_BORDER},
					),
				},
			),
		},

		## ========================================================
		## BOTTOM ACTION BAR
		## ========================================================
		{
			"name" : "exit_button", "type" : "button",
			"x" : START_X, "y" : SCREEN_HEIGHT - 54,
			"text" : T("EMPIRE_V3_BACK", "Geri [ESC]"), "text_color" : COLOR_TEXT,
			"default_image" : MODERN + "secondary_middle_default.tga",
			"over_image" : MODERN + "secondary_middle_hover.tga",
			"down_image" : MODERN + "secondary_middle_pressed.tga",
		},
		{
			"name" : "left_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 - 80, "y" : SCREEN_HEIGHT - 50, "text" : "<", "text_color" : COLOR_TEXT,
			"default_image" : MODERN + "secondary_compact_default.tga",
			"over_image" : MODERN + "secondary_compact_hover.tga",
			"down_image" : MODERN + "secondary_compact_pressed.tga",
		},
		{
			"name" : "right_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 + 8, "y" : SCREEN_HEIGHT - 50, "text" : ">", "text_color" : COLOR_TEXT,
			"default_image" : MODERN + "secondary_compact_default.tga",
			"over_image" : MODERN + "secondary_compact_hover.tga",
			"down_image" : MODERN + "secondary_compact_pressed.tga",
		},
		{
			"name" : "select_button", "type" : "button",
			"x" : START_X + TOTAL_W - 180, "y" : SCREEN_HEIGHT - 52,
			"text" : T("EMPIRE_V3_CONFIRM", "Seçimi Onayla [Enter]"), "text_color" : COLOR_TEXT,
			"default_image" : MODERN + "system_180x25_primary_default.tga",
			"over_image" : MODERN + "system_180x25_primary_hover.tga",
			"down_image" : MODERN + "system_180x25_primary_pressed.tga",
		},
	),
}
