import uiScriptLocale

ROOT_PATH = "d:/ymir work/ui/public/"
LOCALE_PATH = uiScriptLocale.SELECT_PATH
MODERN = "d:/ymir work/ui/modern/"

COLOR_PANEL = 0xD810141C
COLOR_RAISED = 0xFF1A202B
COLOR_CARD_BG = 0x901A202B
COLOR_CARD_SEL = 0xD0242D3B
COLOR_BORDER = 0x803A4556
COLOR_ACCENT = 0xFFD2B46E
COLOR_TEXT = 0xFFF2EDE3
COLOR_MUTED = 0xFF89929F

# Responsive panel positions
LEFT_PANEL_W = min(300, max(250, int(SCREEN_WIDTH * 0.25)))
LEFT_PANEL_H = min(560, SCREEN_HEIGHT - 60)
LEFT_PANEL_X = 24
LEFT_PANEL_Y = max(20, (SCREEN_HEIGHT - LEFT_PANEL_H) // 2)

RIGHT_PANEL_W = min(300, max(250, int(SCREEN_WIDTH * 0.25)))
RIGHT_PANEL_H = min(560, SCREEN_HEIGHT - 60)
RIGHT_PANEL_X = SCREEN_WIDTH - RIGHT_PANEL_W - 24
RIGHT_PANEL_Y = max(20, (SCREEN_HEIGHT - RIGHT_PANEL_H) // 2)

CARD_W = LEFT_PANEL_W - 24
CARD_H = 76
CARD_GAP = 8
CARD_START_Y = 126

window = {
	"name" : "SelectCharacterWindow",
	"x" : 0,
	"y" : 0,
	"width" : SCREEN_WIDTH,
	"height" : SCREEN_HEIGHT,

	"children" :
	(
		## Background Image
		{
			"name" : "BackGround", "type" : "expanded_image", "x" : 0, "y" : 0,
			"x_scale" : float(SCREEN_WIDTH) / 1024.0, "y_scale" : float(SCREEN_HEIGHT) / 768.0,
			"image" : "d:/ymir work/ui/intro/select/select.sub",
		},
		## Dark Shade overlay
		{
			"name" : "BackdropShade", "type" : "bar", "x" : 0, "y" : 0,
			"width" : SCREEN_WIDTH, "height" : SCREEN_HEIGHT, "color" : 0x40000000,
		},

		## ========================================================
		## LEFT PANEL: Character Cards List
		## ========================================================
		{
			"name" : "LeftPanel", "type" : "bar",
			"x" : LEFT_PANEL_X, "y" : LEFT_PANEL_Y, "width" : LEFT_PANEL_W, "height" : LEFT_PANEL_H,
			"color" : COLOR_PANEL,
			"children" :
			(
				## Accent Top Line
				{"name" : "LeftAccent", "type" : "bar", "x" : 0, "y" : 0, "width" : LEFT_PANEL_W, "height" : 3, "color" : COLOR_ACCENT},
				## Border Edges
				{"name" : "LeftBorderL", "style" : ("not_pick",), "type" : "bar", "x" : 0, "y" : 0, "width" : 1, "height" : LEFT_PANEL_H, "color" : COLOR_BORDER},
				{"name" : "LeftBorderR", "style" : ("not_pick",), "type" : "bar", "x" : LEFT_PANEL_W - 1, "y" : 0, "width" : 1, "height" : LEFT_PANEL_H, "color" : COLOR_BORDER},
				{"name" : "LeftBorderB", "style" : ("not_pick",), "type" : "bar", "x" : 0, "y" : LEFT_PANEL_H - 1, "width" : LEFT_PANEL_W, "height" : 1, "color" : COLOR_BORDER},

				## Header: Logo & Title
				{"name" : "BrandLogo", "type" : "image", "x" : 14, "y" : 14, "image" : MODERN + "rokin2_logo.tga"},
				{"name" : "BrandTitle", "type" : "text", "x" : 54, "y" : 14, "fontsize" : "LARGE", "text" : "ROKIN2", "color" : COLOR_ACCENT},
				{"name" : "BrandSubtitle", "type" : "text", "x" : 54, "y" : 34, "text" : "Karakter Secimi", "color" : COLOR_MUTED},

				## Empire Info
				{
					"name" : "EmpireBadge", "type" : "bar", "x" : 12, "y" : 62, "width" : LEFT_PANEL_W - 24, "height" : 46,
					"color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "EmpireFlag_A", "type" : "expanded_image", "x" : 8, "y" : 9, "x_scale" : 0.45, "y_scale" : 0.45, "image" : "d:/ymir work/ui/intro/empire/empireflag_a.sub"},
						{"name" : "EmpireFlag_B", "type" : "expanded_image", "x" : 8, "y" : 9, "x_scale" : 0.45, "y_scale" : 0.45, "image" : "d:/ymir work/ui/intro/empire/empireflag_b.sub"},
						{"name" : "EmpireFlag_C", "type" : "expanded_image", "x" : 8, "y" : 9, "x_scale" : 0.45, "y_scale" : 0.45, "image" : "d:/ymir work/ui/intro/empire/empireflag_c.sub"},
						{"name" : "EmpireName", "type" : "text", "x" : 52, "y" : 15, "text" : uiScriptLocale.SELECT_EMPIRE_NAME, "color" : COLOR_TEXT},
					),
				},

				## Divider Line
				{"name" : "LeftDivider", "type" : "bar", "x" : 12, "y" : 116, "width" : LEFT_PANEL_W - 24, "height" : 1, "color" : COLOR_BORDER},

				## Slot Card 0
				{
					"name" : "slot_card_0", "type" : "bar",
					"x" : 12, "y" : CARD_START_Y + 0 * (CARD_H + CARD_GAP), "width" : CARD_W, "height" : CARD_H,
					"color" : COLOR_CARD_BG,
					"children" :
					(
						{"name" : "slot_card_0_bar", "type" : "bar", "x" : 0, "y" : 0, "width" : 4, "height" : CARD_H, "color" : COLOR_ACCENT},
						{"name" : "slot_card_0_num", "type" : "text", "x" : 12, "y" : 8, "text" : "#1", "color" : COLOR_MUTED},
						{"name" : "slot_card_0_name", "type" : "text", "x" : 34, "y" : 8, "text" : "", "color" : COLOR_TEXT},
						{"name" : "slot_card_0_level", "type" : "text", "x" : CARD_W - 14, "y" : 8, "text" : "", "text_horizontal_align" : "right", "color" : COLOR_ACCENT},
						{"name" : "slot_card_0_desc", "type" : "text", "x" : 12, "y" : 28, "text" : "", "color" : COLOR_MUTED},
						{"name" : "slot_card_0_time", "type" : "text", "x" : 12, "y" : 48, "text" : "", "color" : 0xFFB0B8C4},
						{"name" : "slot_card_0_empty_title", "type" : "text", "x" : CARD_W // 2, "y" : 18, "text_horizontal_align" : "center", "text" : "+ BOS SLOT #1", "color" : COLOR_MUTED},
						{"name" : "slot_card_0_empty_desc", "type" : "text", "x" : CARD_W // 2, "y" : 40, "text_horizontal_align" : "center", "text" : "Karakter Olustur", "color" : 0xFF657286},
						{
							"name" : "slot_card_0_btn", "type" : "button",
							"x" : 0, "y" : 0, "width" : CARD_W, "height" : CARD_H,
							"default_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"over_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"down_image" : ROOT_PATH + "Parameter_Slot_00.sub",
						},
					),
				},

				## Slot Card 1
				{
					"name" : "slot_card_1", "type" : "bar",
					"x" : 12, "y" : CARD_START_Y + 1 * (CARD_H + CARD_GAP), "width" : CARD_W, "height" : CARD_H,
					"color" : COLOR_CARD_BG,
					"children" :
					(
						{"name" : "slot_card_1_bar", "type" : "bar", "x" : 0, "y" : 0, "width" : 4, "height" : CARD_H, "color" : COLOR_ACCENT},
						{"name" : "slot_card_1_num", "type" : "text", "x" : 12, "y" : 8, "text" : "#2", "color" : COLOR_MUTED},
						{"name" : "slot_card_1_name", "type" : "text", "x" : 34, "y" : 8, "text" : "", "color" : COLOR_TEXT},
						{"name" : "slot_card_1_level", "type" : "text", "x" : CARD_W - 14, "y" : 8, "text" : "", "text_horizontal_align" : "right", "color" : COLOR_ACCENT},
						{"name" : "slot_card_1_desc", "type" : "text", "x" : 12, "y" : 28, "text" : "", "color" : COLOR_MUTED},
						{"name" : "slot_card_1_time", "type" : "text", "x" : 12, "y" : 48, "text" : "", "color" : 0xFFB0B8C4},
						{"name" : "slot_card_1_empty_title", "type" : "text", "x" : CARD_W // 2, "y" : 18, "text_horizontal_align" : "center", "text" : "+ BOS SLOT #2", "color" : COLOR_MUTED},
						{"name" : "slot_card_1_empty_desc", "type" : "text", "x" : CARD_W // 2, "y" : 40, "text_horizontal_align" : "center", "text" : "Karakter Olustur", "color" : 0xFF657286},
						{
							"name" : "slot_card_1_btn", "type" : "button",
							"x" : 0, "y" : 0, "width" : CARD_W, "height" : CARD_H,
							"default_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"over_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"down_image" : ROOT_PATH + "Parameter_Slot_00.sub",
						},
					),
				},

				## Slot Card 2
				{
					"name" : "slot_card_2", "type" : "bar",
					"x" : 12, "y" : CARD_START_Y + 2 * (CARD_H + CARD_GAP), "width" : CARD_W, "height" : CARD_H,
					"color" : COLOR_CARD_BG,
					"children" :
					(
						{"name" : "slot_card_2_bar", "type" : "bar", "x" : 0, "y" : 0, "width" : 4, "height" : CARD_H, "color" : COLOR_ACCENT},
						{"name" : "slot_card_2_num", "type" : "text", "x" : 12, "y" : 8, "text" : "#3", "color" : COLOR_MUTED},
						{"name" : "slot_card_2_name", "type" : "text", "x" : 34, "y" : 8, "text" : "", "color" : COLOR_TEXT},
						{"name" : "slot_card_2_level", "type" : "text", "x" : CARD_W - 14, "y" : 8, "text" : "", "text_horizontal_align" : "right", "color" : COLOR_ACCENT},
						{"name" : "slot_card_2_desc", "type" : "text", "x" : 12, "y" : 28, "text" : "", "color" : COLOR_MUTED},
						{"name" : "slot_card_2_time", "type" : "text", "x" : 12, "y" : 48, "text" : "", "color" : 0xFFB0B8C4},
						{"name" : "slot_card_2_empty_title", "type" : "text", "x" : CARD_W // 2, "y" : 18, "text_horizontal_align" : "center", "text" : "+ BOS SLOT #3", "color" : COLOR_MUTED},
						{"name" : "slot_card_2_empty_desc", "type" : "text", "x" : CARD_W // 2, "y" : 40, "text_horizontal_align" : "center", "text" : "Karakter Olustur", "color" : 0xFF657286},
						{
							"name" : "slot_card_2_btn", "type" : "button",
							"x" : 0, "y" : 0, "width" : CARD_W, "height" : CARD_H,
							"default_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"over_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"down_image" : ROOT_PATH + "Parameter_Slot_00.sub",
						},
					),
				},

				## Slot Card 3
				{
					"name" : "slot_card_3", "type" : "bar",
					"x" : 12, "y" : CARD_START_Y + 3 * (CARD_H + CARD_GAP), "width" : CARD_W, "height" : CARD_H,
					"color" : COLOR_CARD_BG,
					"children" :
					(
						{"name" : "slot_card_3_bar", "type" : "bar", "x" : 0, "y" : 0, "width" : 4, "height" : CARD_H, "color" : COLOR_ACCENT},
						{"name" : "slot_card_3_num", "type" : "text", "x" : 12, "y" : 8, "text" : "#4", "color" : COLOR_MUTED},
						{"name" : "slot_card_3_name", "type" : "text", "x" : 34, "y" : 8, "text" : "", "color" : COLOR_TEXT},
						{"name" : "slot_card_3_level", "type" : "text", "x" : CARD_W - 14, "y" : 8, "text" : "", "text_horizontal_align" : "right", "color" : COLOR_ACCENT},
						{"name" : "slot_card_3_desc", "type" : "text", "x" : 12, "y" : 28, "text" : "", "color" : COLOR_MUTED},
						{"name" : "slot_card_3_time", "type" : "text", "x" : 12, "y" : 48, "text" : "", "color" : 0xFFB0B8C4},
						{"name" : "slot_card_3_empty_title", "type" : "text", "x" : CARD_W // 2, "y" : 18, "text_horizontal_align" : "center", "text" : "+ BOS SLOT #4", "color" : COLOR_MUTED},
						{"name" : "slot_card_3_empty_desc", "type" : "text", "x" : CARD_W // 2, "y" : 40, "text_horizontal_align" : "center", "text" : "Karakter Olustur", "color" : 0xFF657286},
						{
							"name" : "slot_card_3_btn", "type" : "button",
							"x" : 0, "y" : 0, "width" : CARD_W, "height" : CARD_H,
							"default_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"over_image" : ROOT_PATH + "Parameter_Slot_00.sub",
							"down_image" : ROOT_PATH + "Parameter_Slot_00.sub",
						},
					),
				},
			),
		},

		## ========================================================
		## RIGHT PANEL: Character Details & Actions
		## ========================================================
		{
			"name" : "RightPanel", "type" : "bar",
			"x" : RIGHT_PANEL_X, "y" : RIGHT_PANEL_Y, "width" : RIGHT_PANEL_W, "height" : RIGHT_PANEL_H,
			"color" : COLOR_PANEL,
			"children" :
			(
				## Accent Top Line
				{"name" : "RightAccent", "type" : "bar", "x" : 0, "y" : 0, "width" : RIGHT_PANEL_W, "height" : 3, "color" : COLOR_ACCENT},
				## Border Edges
				{"name" : "RightBorderL", "style" : ("not_pick",), "type" : "bar", "x" : 0, "y" : 0, "width" : 1, "height" : RIGHT_PANEL_H, "color" : COLOR_BORDER},
				{"name" : "RightBorderR", "style" : ("not_pick",), "type" : "bar", "x" : RIGHT_PANEL_W - 1, "y" : 0, "width" : 1, "height" : RIGHT_PANEL_H, "color" : COLOR_BORDER},
				{"name" : "RightBorderB", "style" : ("not_pick",), "type" : "bar", "x" : 0, "y" : RIGHT_PANEL_H - 1, "width" : RIGHT_PANEL_W, "height" : 1, "color" : COLOR_BORDER},

				## Header
				{"name" : "DetailCaption", "type" : "text", "x" : 16, "y" : 14, "text" : "KARAKTER DETAYI", "color" : COLOR_ACCENT},

				## Class Names (images that fade in depending on selected race)
				{"name" : "name_warrior", "type" : "image", "x" : 16, "y" : 36, "image" : LOCALE_PATH + "name_warrior.sub"},
				{"name" : "name_assassin", "type" : "image", "x" : 16, "y" : 36, "image" : LOCALE_PATH + "name_assassin.sub"},
				{"name" : "name_sura", "type" : "image", "x" : 16, "y" : 36, "image" : LOCALE_PATH + "name_sura.sub"},
				{"name" : "name_shaman", "type" : "image", "x" : 16, "y" : 36, "image" : LOCALE_PATH + "name_shaman.sub"},

				## Character Name & Level Box
				{
					"name" : "NameLevelBox", "type" : "bar", "x" : 14, "y" : 70, "width" : RIGHT_PANEL_W - 28, "height" : 50,
					"color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "NameCaption", "type" : "text", "x" : 12, "y" : 6, "text" : uiScriptLocale.SELECT_NAME, "color" : COLOR_MUTED},
						{"name" : "character_name_value", "type" : "text", "x" : 12, "y" : 24, "text" : "", "fontsize" : "LARGE", "color" : COLOR_TEXT},
						{"name" : "LevelCaption", "type" : "text", "x" : RIGHT_PANEL_W - 40, "y" : 6, "text_horizontal_align" : "right", "text" : uiScriptLocale.SELECT_LEVEL, "color" : COLOR_MUTED},
						{"name" : "character_level_value", "type" : "text", "x" : RIGHT_PANEL_W - 40, "y" : 24, "text_horizontal_align" : "right", "text" : "", "fontsize" : "LARGE", "color" : COLOR_ACCENT},
					),
				},

				## Guild & Playtime Box
				{
					"name" : "GuildTimeBox", "type" : "bar", "x" : 14, "y" : 128, "width" : RIGHT_PANEL_W - 28, "height" : 50,
					"color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "GuildCaption", "type" : "text", "x" : 12, "y" : 6, "text" : "Lonca:", "color" : COLOR_MUTED},
						{"name" : "GuildName", "type" : "text", "x" : 65, "y" : 6, "text" : uiScriptLocale.SELECT_NO_GUILD, "color" : COLOR_TEXT},
						{"name" : "PlayTimeCaption", "type" : "text", "x" : 12, "y" : 26, "text" : "Sure:", "color" : COLOR_MUTED},
						{"name" : "character_play_time_value", "type" : "text", "x" : 65, "y" : 26, "text" : "", "color" : 0xFFB0B8C4},
					),
				},

				## Stats Section
				{"name" : "StatsCaption", "type" : "text", "x" : 16, "y" : 188, "text" : "STATLAR", "color" : COLOR_MUTED},

				# HTH / CON (Canlilik)
				{"name" : "hth_label", "type" : "text", "x" : 16, "y" : 212, "text" : "HTH", "color" : COLOR_TEXT},
				{"name" : "gauge_hth", "type" : "gauge", "x" : 54, "y" : 214, "width" : RIGHT_PANEL_W - 120, "color" : "red"},
				{"name" : "character_hth_value", "type" : "text", "x" : RIGHT_PANEL_W - 24, "y" : 212, "text_horizontal_align" : "right", "text" : "0", "color" : COLOR_TEXT},

				# INT (Zeka)
				{"name" : "int_label", "type" : "text", "x" : 16, "y" : 238, "text" : "INT", "color" : COLOR_TEXT},
				{"name" : "gauge_int", "type" : "gauge", "x" : 54, "y" : 240, "width" : RIGHT_PANEL_W - 120, "color" : "pink"},
				{"name" : "character_int_value", "type" : "text", "x" : RIGHT_PANEL_W - 24, "y" : 238, "text_horizontal_align" : "right", "text" : "0", "color" : COLOR_TEXT},

				# STR (Guc)
				{"name" : "str_label", "type" : "text", "x" : 16, "y" : 264, "text" : "STR", "color" : COLOR_TEXT},
				{"name" : "gauge_str", "type" : "gauge", "x" : 54, "y" : 266, "width" : RIGHT_PANEL_W - 120, "color" : "purple"},
				{"name" : "character_str_value", "type" : "text", "x" : RIGHT_PANEL_W - 24, "y" : 264, "text_horizontal_align" : "right", "text" : "0", "color" : COLOR_TEXT},

				# DEX (Ceviklik)
				{"name" : "dex_label", "type" : "text", "x" : 16, "y" : 290, "text" : "DEX", "color" : COLOR_TEXT},
				{"name" : "gauge_dex", "type" : "gauge", "x" : 54, "y" : 292, "width" : RIGHT_PANEL_W - 120, "color" : "blue"},
				{"name" : "character_dex_value", "type" : "text", "x" : RIGHT_PANEL_W - 24, "y" : 290, "text_horizontal_align" : "right", "text" : "0", "color" : COLOR_TEXT},

				## Action Buttons
				{
					"name" : "start_button", "type" : "button",
					"x" : 14, "y" : RIGHT_PANEL_H - 100,
					"text" : "Oyuna Basla [Enter]", "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "primary_large_default.tga",
					"over_image" : MODERN + "primary_large_hover.tga",
					"down_image" : MODERN + "primary_large_pressed.tga",
					"disable_image" : MODERN + "primary_large_disabled.tga",
				},
				{
					"name" : "create_button", "type" : "button",
					"x" : 14, "y" : RIGHT_PANEL_H - 100,
					"text" : "Karakter Yarat [Enter]", "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "primary_large_default.tga",
					"over_image" : MODERN + "primary_large_hover.tga",
					"down_image" : MODERN + "primary_large_pressed.tga",
					"disable_image" : MODERN + "primary_large_disabled.tga",
				},
				{
					"name" : "delete_button", "type" : "button",
					"x" : 14, "y" : RIGHT_PANEL_H - 46,
					"text" : "Karakteri Sil", "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "danger_middle_default.tga",
					"over_image" : MODERN + "danger_middle_hover.tga",
					"down_image" : MODERN + "danger_middle_pressed.tga",
					"disable_image" : MODERN + "danger_middle_disabled.tga",
				},
				{
					"name" : "exit_button", "type" : "button",
					"x" : RIGHT_PANEL_W - 14 - 110, "y" : RIGHT_PANEL_H - 46,
					"text" : "Cikis [ESC]", "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "secondary_middle_default.tga",
					"over_image" : MODERN + "secondary_middle_hover.tga",
					"down_image" : MODERN + "secondary_middle_pressed.tga",
					"disable_image" : MODERN + "secondary_middle_disabled.tga",
				},
			),
		},

		## ========================================================
		## CENTER CAROUSEL NAVIGATION ARROWS
		## ========================================================
		{
			"name" : "left_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 - 70, "y" : SCREEN_HEIGHT - 60,
			"default_image" : "d:/ymir work/ui/intro/select/dragon_left_button_01.sub",
			"over_image" : "d:/ymir work/ui/intro/select/dragon_left_button_02.sub",
			"down_image" : "d:/ymir work/ui/intro/select/dragon_left_button_03.sub",
		},
		{
			"name" : "right_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 + 35, "y" : SCREEN_HEIGHT - 60,
			"default_image" : "d:/ymir work/ui/intro/select/dragon_right_button_01.sub",
			"over_image" : "d:/ymir work/ui/intro/select/dragon_right_button_02.sub",
			"down_image" : "d:/ymir work/ui/intro/select/dragon_right_button_03.sub",
		},
	),
}
