import uiScriptLocale

if "SCREEN_WIDTH" not in globals():
	SCREEN_WIDTH = 1024
if "SCREEN_HEIGHT" not in globals():
	SCREEN_HEIGHT = 768

ROOT_PATH = "d:/ymir work/ui/public/"
LOCALE_PATH = uiScriptLocale.EMPIRE_PATH
MODERN = "d:/ymir work/ui/modern/"

# Color Tokens
COLOR_PANEL   = 0xD810141C
COLOR_RAISED  = 0xFF1A202B
COLOR_ACCENT  = 0xFFD2B46E
COLOR_TEXT    = 0xFFF2EDE3
COLOR_MUTED   = 0xFF89929F
COLOR_BORDER  = 0xFF2A3441
COLOR_LINE    = 0xFF354152

CARD_W = 250
CARD_H = 390
CARD_GAP = 24
TOTAL_W = CARD_W * 3 + CARD_GAP * 2
START_X = (SCREEN_WIDTH - TOTAL_W) // 2
CARD_Y = max(68, (SCREEN_HEIGHT - CARD_H - 120) // 2)

LORE_W = TOTAL_W
LORE_H = 84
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
			"color" : 0xC00A0D14,
			"children" :
			(
				{"name" : "HeaderTitle", "type" : "text", "x" : SCREEN_WIDTH // 2, "y" : 10, "text" : "IMPARATORLUK SECIMI", "all_align" : "center", "color" : COLOR_ACCENT},
				{"name" : "HeaderSubtitle", "type" : "text", "x" : SCREEN_WIDTH // 2, "y" : 30, "text" : "Sadakatini sunacagin kralligi sec. Her imparatorlugun kendi tarihi ve felsefesi vardir.", "all_align" : "center", "color" : COLOR_MUTED},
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
				{"name" : "shinsoo_top_strip", "type" : "bar", "x" : 0, "y" : 0, "width" : CARD_W, "height" : 4, "color" : 0xFFD94848},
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
							"x" : 0, "y" : 0, "horizontal_align" : "center", "vertical_align" : "center",
							"image" : "d:/ymir work/ui/intro/empire/empireflag_a.sub"
						},
					),
				},

				## Title & Slogan
				{"name" : "shinsoo_name", "type" : "text", "x" : CARD_W // 2, "y" : 142, "text" : "Shinsoo Kralligi", "all_align" : "center", "color" : 0xFFFF6B6B},
				{"name" : "shinsoo_tagline", "type" : "text", "x" : CARD_W // 2, "y" : 162, "text" : "Ticaret, Refah & Savunma", "all_align" : "center", "color" : COLOR_MUTED},
				{"name" : "shinsoo_div", "type" : "line", "x" : 16, "y" : 180, "width" : CARD_W - 32, "height" : 0, "color" : COLOR_LINE},

				## Traits & Lore Summary
				{
					"name" : "shinsoo_traits_box", "type" : "bar", "x" : 16, "y" : 190, "width" : CARD_W - 32, "height" : 136, "color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "st1", "type" : "text", "x" : 10, "y" : 10, "text" : "* Kitanin guney ticaret kalbi", "color" : COLOR_TEXT},
						{"name" : "st2", "type" : "text", "x" : 10, "y" : 34, "text" : "* Guclu savunma & zengin pazar", "color" : COLOR_TEXT},
						{"name" : "st3", "type" : "text", "x" : 10, "y" : 58, "text" : "* Tuccar ve sadik koruyucular", "color" : COLOR_TEXT},
						{"name" : "st4", "type" : "text", "x" : 10, "y" : 82, "text" : "* Lider: Yoon-Yoing", "color" : COLOR_MUTED},
						{"name" : "st5", "type" : "text", "x" : 10, "y" : 106, "text" : "* Renk: Kirmizi Ejderha", "color" : 0xFFFF6B6B},
					),
				},

				## Card Select Button
				{
					"name" : "empire_card_button_1", "type" : "button",
					"x" : 16, "y" : CARD_H - 46, "text" : "Shinsoo'yu Sec  [1]", "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "secondary_middle_default.tga",
					"over_image" : MODERN + "secondary_middle_hover.tga",
					"down_image" : MODERN + "secondary_middle_pressed.tga",
				},

				## Click area & flag area bindings for engine
				{
					"name" : "EmpireArea_A", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : "d:/ymir work/ui/intro/empire/empirearea_a.sub"
				},
				{
					"name" : "EmpireAreaFlag_A", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : "d:/ymir work/ui/intro/empire/empireareaflag_a.sub"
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
							"x" : 0, "y" : 0, "horizontal_align" : "center", "vertical_align" : "center",
							"image" : "d:/ymir work/ui/intro/empire/empireflag_b.sub"
						},
					),
				},

				## Title & Slogan
				{"name" : "chunjo_name", "type" : "text", "x" : CARD_W // 2, "y" : 142, "text" : "Chunjo Kralligi", "all_align" : "center", "color" : 0xFFFFE066},
				{"name" : "chunjo_tagline", "type" : "text", "x" : CARD_W // 2, "y" : 162, "text" : "Ruhani Inanc & Kadim Buyu", "all_align" : "center", "color" : COLOR_MUTED},
				{"name" : "chunjo_div", "type" : "line", "x" : 16, "y" : 180, "width" : CARD_W - 32, "height" : 0, "color" : COLOR_LINE},

				## Traits & Lore Summary
				{
					"name" : "chunjo_traits_box", "type" : "bar", "x" : 16, "y" : 190, "width" : CARD_W - 32, "height" : 136, "color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "ct1", "type" : "text", "x" : 10, "y" : 10, "text" : "* Bati kitasinda ruhani liderlik", "color" : COLOR_TEXT},
						{"name" : "ct2", "type" : "text", "x" : 10, "y" : 34, "text" : "* Kadim buyu direnci ve bilgelik", "color" : COLOR_TEXT},
						{"name" : "ct3", "type" : "text", "x" : 10, "y" : 58, "text" : "* Mistik tapinaklar ve irade", "color" : COLOR_TEXT},
						{"name" : "ct4", "type" : "text", "x" : 10, "y" : 82, "text" : "* Lider: Yoon-Young", "color" : COLOR_MUTED},
						{"name" : "ct5", "type" : "text", "x" : 10, "y" : 106, "text" : "* Renk: Sari Sahin", "color" : 0xFFFFE066},
					),
				},

				## Card Select Button
				{
					"name" : "empire_card_button_2", "type" : "button",
					"x" : 16, "y" : CARD_H - 46, "text" : "Chunjo'yu Sec  [2]", "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "secondary_middle_default.tga",
					"over_image" : MODERN + "secondary_middle_hover.tga",
					"down_image" : MODERN + "secondary_middle_pressed.tga",
				},

				## Click area & flag area bindings for engine
				{
					"name" : "EmpireArea_B", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : "d:/ymir work/ui/intro/empire/empirearea_b.sub"
				},
				{
					"name" : "EmpireAreaFlag_B", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : "d:/ymir work/ui/intro/empire/empireareaflag_b.sub"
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
							"x" : 0, "y" : 0, "horizontal_align" : "center", "vertical_align" : "center",
							"image" : "d:/ymir work/ui/intro/empire/empireflag_c.sub"
						},
					),
				},

				## Title & Slogan
				{"name" : "jinno_name", "type" : "text", "x" : CARD_W // 2, "y" : 142, "text" : "Jinno Kralligi", "all_align" : "center", "color" : 0xFF74C0FC},
				{"name" : "jinno_tagline", "type" : "text", "x" : CARD_W // 2, "y" : 162, "text" : "Askeri Disiplin & Kudret", "all_align" : "center", "color" : COLOR_MUTED},
				{"name" : "jinno_div", "type" : "line", "x" : 16, "y" : 180, "width" : CARD_W - 32, "height" : 0, "color" : COLOR_LINE},

				## Traits & Lore Summary
				{
					"name" : "jinno_traits_box", "type" : "bar", "x" : 16, "y" : 190, "width" : CARD_W - 32, "height" : 136, "color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "jt1", "type" : "text", "x" : 10, "y" : 10, "text" : "* Dogu kitasinda askeri nizam", "color" : COLOR_TEXT},
						{"name" : "jt2", "type" : "text", "x" : 10, "y" : 34, "text" : "* Sarsilmaz disiplin & fetih", "color" : COLOR_TEXT},
						{"name" : "jt3", "type" : "text", "x" : 10, "y" : 58, "text" : "* Kudretli generaller & ordular", "color" : COLOR_TEXT},
						{"name" : "jt4", "type" : "text", "x" : 10, "y" : 82, "text" : "* Lider: Ee-Ryoong", "color" : COLOR_MUTED},
						{"name" : "jt5", "type" : "text", "x" : 10, "y" : 106, "text" : "* Renk: Mavi Kaplan", "color" : 0xFF74C0FC},
					),
				},

				## Card Select Button
				{
					"name" : "empire_card_button_3", "type" : "button",
					"x" : 16, "y" : CARD_H - 46, "text" : "Jinno'yu Sec  [3]", "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "secondary_middle_default.tga",
					"over_image" : MODERN + "secondary_middle_hover.tga",
					"down_image" : MODERN + "secondary_middle_pressed.tga",
				},

				## Click area & flag area bindings for engine
				{
					"name" : "EmpireArea_C", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : "d:/ymir work/ui/intro/empire/empirearea_c.sub"
				},
				{
					"name" : "EmpireAreaFlag_C", "type" : "expanded_image",
					"x" : 0, "y" : 0, "image" : "d:/ymir work/ui/intro/empire/empireareaflag_c.sub"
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
					"color" : 0xFF141A23,

					"children" :
					(
						{
							"name" : "prev_text_button", "type" : "button",
							"x" : LORE_W - 20 - 100, "y" : LORE_H - 12 - 24, "text" : uiScriptLocale.EMPIRE_PREV,
							"default_image" : ROOT_PATH + "Small_Button_01.sub",
							"over_image" : ROOT_PATH + "Small_Button_02.sub",
							"down_image" : ROOT_PATH + "Small_Button_03.sub",
						},
						{
							"name" : "next_text_button", "type" : "button",
							"x" : LORE_W - 20 - 52, "y" : LORE_H - 12 - 24, "text" : uiScriptLocale.EMPIRE_NEXT,
							"default_image" : ROOT_PATH + "Small_Button_01.sub",
							"over_image" : ROOT_PATH + "Small_Button_02.sub",
							"down_image" : ROOT_PATH + "Small_Button_03.sub",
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
			"text" : "Geri [ESC]", "text_color" : COLOR_TEXT,
			"default_image" : MODERN + "secondary_middle_default.tga",
			"over_image" : MODERN + "secondary_middle_hover.tga",
			"down_image" : MODERN + "secondary_middle_pressed.tga",
		},
		{
			"name" : "left_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 - 70, "y" : SCREEN_HEIGHT - 54,
			"default_image" : "d:/ymir work/ui/intro/select/left_button_01.sub",
			"over_image" : "d:/ymir work/ui/intro/select/left_button_02.sub",
			"down_image" : "d:/ymir work/ui/intro/select/left_button_03.sub",
		},
		{
			"name" : "right_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 + 35, "y" : SCREEN_HEIGHT - 54,
			"default_image" : "d:/ymir work/ui/intro/select/right_button_01.sub",
			"over_image" : "d:/ymir work/ui/intro/select/right_button_02.sub",
			"down_image" : "d:/ymir work/ui/intro/select/right_button_03.sub",
		},
		{
			"name" : "select_button", "type" : "button",
			"x" : START_X + TOTAL_W - 190, "y" : SCREEN_HEIGHT - 58,
			"text" : "Secimi Onayla [Enter]", "text_color" : COLOR_TEXT,
			"default_image" : MODERN + "primary_large_default.tga",
			"over_image" : MODERN + "primary_large_hover.tga",
			"down_image" : MODERN + "primary_large_pressed.tga",
		},
	),
}
