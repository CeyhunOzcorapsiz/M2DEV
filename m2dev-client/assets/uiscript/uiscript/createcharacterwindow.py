import uiScriptLocale

if "SCREEN_WIDTH" not in globals():
	SCREEN_WIDTH = 1024
if "SCREEN_HEIGHT" not in globals():
	SCREEN_HEIGHT = 768

ROOT_PATH = "d:/ymir work/ui/public/"
MODERN_UI = "d:/ymir work/ui/modern/"
LOCALE_PATH = uiScriptLocale.SELECT_PATH
MODERN = "d:/ymir work/ui/modern/"

# Color Tokens (Consistent with A1 & Modern Design System)
COLOR_PANEL   = 0xD80F1715
COLOR_RAISED  = 0xFF1D2B27
COLOR_ACCENT  = 0xFFC9A45C
COLOR_TEXT    = 0xFFEEF2EC
COLOR_MUTED   = 0xFF7D8A84
COLOR_BORDER  = 0xFF2B3B36
COLOR_LINE    = 0xFF34483F

LEFT_PANEL_W = 220
LEFT_PANEL_H = min(540, SCREEN_HEIGHT - 90)
LEFT_PANEL_X = 35
LEFT_PANEL_Y = (SCREEN_HEIGHT - LEFT_PANEL_H) // 2

RIGHT_PANEL_W = 320
RIGHT_PANEL_H = min(540, SCREEN_HEIGHT - 90)
RIGHT_PANEL_X = SCREEN_WIDTH - RIGHT_PANEL_W - 35
RIGHT_PANEL_Y = (SCREEN_HEIGHT - RIGHT_PANEL_H) // 2

window = {
	"name" : "CreateCharacterWindow",

	"x" : 0,
	"y" : 0,

	"width" : SCREEN_WIDTH,
	"height" : SCREEN_HEIGHT,

	"children" :
	(
		## Fullscreen Background & Subtle Tint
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
				{"name" : "HeaderTitle", "type" : "text", "x" : 0, "y" : -10, "text" : uiScriptLocale.CREATE_MODERN_TITLE, "all_align" : "center", "color" : COLOR_ACCENT},
				{"name" : "HeaderSubtitle", "type" : "text", "x" : 0, "y" : 10, "text" : uiScriptLocale.CREATE_MODERN_SUBTITLE, "all_align" : "center", "color" : COLOR_MUTED},
				{"name" : "HeaderBorder", "type" : "line", "x" : 0, "y" : 53, "width" : SCREEN_WIDTH, "height" : 0, "color" : COLOR_BORDER},
			),
		},

		## ========================================================
		## LEFT PANEL: CLASS & APPEARANCE SELECTION
		## ========================================================
		{
			"name" : "LeftPanel", "type" : "bar",
			"x" : LEFT_PANEL_X, "y" : LEFT_PANEL_Y,
			"width" : LEFT_PANEL_W, "height" : LEFT_PANEL_H,
			"color" : COLOR_PANEL,

			"children" :
			(
				## Outer Accent Border
				{"name" : "LP_Top", "type" : "line", "x" : 0, "y" : 0, "width" : LEFT_PANEL_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "LP_Bottom", "type" : "line", "x" : 0, "y" : LEFT_PANEL_H - 1, "width" : LEFT_PANEL_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "LP_Left", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : LEFT_PANEL_H, "color" : COLOR_BORDER},
				{"name" : "LP_Right", "type" : "line", "x" : LEFT_PANEL_W - 1, "y" : 0, "width" : 0, "height" : LEFT_PANEL_H, "color" : COLOR_BORDER},

				## Header
				{"name" : "ClassSectionCaption", "type" : "text", "x" : 14, "y" : 12, "text" : uiScriptLocale.CREATE_MODERN_CLASS, "color" : COLOR_ACCENT},

				## Class 0: Warrior
				{
					"name" : "class_button_0", "type" : "radio_button",
					"x" : 12, "y" : 36,
					"text" : uiScriptLocale.CREATE_MODERN_WARRIOR,
					"default_image" : MODERN_UI + "system_180x25_secondary_default.tga",
					"over_image" : MODERN_UI + "system_180x25_secondary_hover.tga",
					"down_image" : MODERN_UI + "system_180x25_primary_default.tga",
				},
				{"name" : "class_sub_0", "type" : "text", "x" : 20, "y" : 58, "text" : uiScriptLocale.CREATE_MODERN_WARRIOR_SUB, "color" : COLOR_MUTED},

				## Class 1: Assassin
				{
					"name" : "class_button_1", "type" : "radio_button",
					"x" : 12, "y" : 80,
					"text" : uiScriptLocale.CREATE_MODERN_ASSASSIN,
					"default_image" : MODERN_UI + "system_180x25_secondary_default.tga",
					"over_image" : MODERN_UI + "system_180x25_secondary_hover.tga",
					"down_image" : MODERN_UI + "system_180x25_primary_default.tga",
				},
				{"name" : "class_sub_1", "type" : "text", "x" : 20, "y" : 102, "text" : uiScriptLocale.CREATE_MODERN_ASSASSIN_SUB, "color" : COLOR_MUTED},

				## Class 2: Sura
				{
					"name" : "class_button_2", "type" : "radio_button",
					"x" : 12, "y" : 124,
					"text" : uiScriptLocale.CREATE_MODERN_SURA,
					"default_image" : MODERN_UI + "system_180x25_secondary_default.tga",
					"over_image" : MODERN_UI + "system_180x25_secondary_hover.tga",
					"down_image" : MODERN_UI + "system_180x25_primary_default.tga",
				},
				{"name" : "class_sub_2", "type" : "text", "x" : 20, "y" : 146, "text" : uiScriptLocale.CREATE_MODERN_SURA_SUB, "color" : COLOR_MUTED},

				## Class 3: Shaman
				{
					"name" : "class_button_3", "type" : "radio_button",
					"x" : 12, "y" : 168,
					"text" : uiScriptLocale.CREATE_MODERN_SHAMAN,
					"default_image" : MODERN_UI + "system_180x25_secondary_default.tga",
					"over_image" : MODERN_UI + "system_180x25_secondary_hover.tga",
					"down_image" : MODERN_UI + "system_180x25_primary_default.tga",
				},
				{"name" : "class_sub_3", "type" : "text", "x" : 20, "y" : 190, "text" : uiScriptLocale.CREATE_MODERN_SHAMAN_SUB, "color" : COLOR_MUTED},

				## Appearance Divider
				{"name" : "AppDivider", "type" : "line", "x" : 12, "y" : 220, "width" : LEFT_PANEL_W - 24, "height" : 0, "color" : COLOR_LINE},
				{"name" : "AppearanceCaption", "type" : "text", "x" : 14, "y" : 232, "text" : uiScriptLocale.CREATE_MODERN_APPEARANCE, "color" : COLOR_ACCENT},

				## Gender Selection
				{"name" : "character_gender", "type" : "text", "x" : 14, "y" : 258, "text" : uiScriptLocale.CREATE_MODERN_GENDER, "color" : COLOR_TEXT},
				{
					"name" : "gender_button_01", "type" : "radio_button",
					"x" : 14, "y" : 278, "text" : uiScriptLocale.CREATE_MAN,
					"default_image" : MODERN_UI + "system_61x21_secondary_default.tga",
					"over_image"	: MODERN_UI + "system_61x21_secondary_hover.tga",
					"down_image"	: MODERN_UI + "system_61x21_primary_default.tga",
				},
				{
					"name" : "gender_button_02", "type" : "radio_button",
					"x" : 110, "y" : 278, "text" : uiScriptLocale.CREATE_WOMAN,
					"default_image" : MODERN_UI + "system_61x21_secondary_default.tga",
					"over_image"	: MODERN_UI + "system_61x21_secondary_hover.tga",
					"down_image"	: MODERN_UI + "system_61x21_primary_default.tga",
				},

				## Shape / Style Selection
				{"name" : "character_shape", "type" : "text", "x" : 14, "y" : 318, "text" : uiScriptLocale.CREATE_MODERN_SHAPE, "color" : COLOR_TEXT},
				{
					"name" : "shape_button_01", "type" : "radio_button",
					"x" : 14, "y" : 338, "text" : uiScriptLocale.CREATE_MODERN_STYLE1,
					"default_image" : MODERN_UI + "system_61x21_secondary_default.tga",
					"over_image" : MODERN_UI + "system_61x21_secondary_hover.tga",
					"down_image" : MODERN_UI + "system_61x21_primary_default.tga",
				},
				{
					"name" : "shape_button_02", "type" : "radio_button",
					"x" : 110, "y" : 338, "text" : uiScriptLocale.CREATE_MODERN_STYLE2,
					"default_image" : MODERN_UI + "system_61x21_secondary_default.tga",
					"over_image" : MODERN_UI + "system_61x21_secondary_hover.tga",
					"down_image" : MODERN_UI + "system_61x21_primary_default.tga",
				},

				## Hotkey Tips
				{"name" : "TipsBox", "type" : "bar", "x" : 12, "y" : LEFT_PANEL_H - 64, "width" : LEFT_PANEL_W - 24, "height" : 52, "color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "Tip1", "type" : "text", "x" : 8, "y" : 8, "text" : uiScriptLocale.CREATE_MODERN_TIP_CLASS, "color" : COLOR_MUTED},
						{"name" : "Tip2", "type" : "text", "x" : 8, "y" : 28, "text" : uiScriptLocale.CREATE_MODERN_TIP_ROTATE, "color" : COLOR_MUTED},
					),
				},
			),
		},

		## ========================================================
		## RIGHT PANEL: DETAILS, SUBCLASSES, STATS & NAME
		## ========================================================
		{
			"name" : "RightPanel", "type" : "bar",
			"x" : RIGHT_PANEL_X, "y" : RIGHT_PANEL_Y,
			"width" : RIGHT_PANEL_W, "height" : RIGHT_PANEL_H,
			"color" : COLOR_PANEL,

			"children" :
			(
				## Outer Accent Border
				{"name" : "RP_Top", "type" : "line", "x" : 0, "y" : 0, "width" : RIGHT_PANEL_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "RP_Bottom", "type" : "line", "x" : 0, "y" : RIGHT_PANEL_H - 1, "width" : RIGHT_PANEL_W, "height" : 0, "color" : COLOR_BORDER},
				{"name" : "RP_Left", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : RIGHT_PANEL_H, "color" : COLOR_BORDER},
				{"name" : "RP_Right", "type" : "line", "x" : RIGHT_PANEL_W - 1, "y" : 0, "width" : 0, "height" : RIGHT_PANEL_H, "color" : COLOR_BORDER},

				## Class Header
				{"name" : "ClassDetailsCaption", "type" : "text", "x" : 14, "y" : 10, "text" : uiScriptLocale.CREATE_MODERN_DETAIL, "color" : COLOR_ACCENT},
				{"name" : "class_name_display", "type" : "text", "x" : 14, "y" : 28, "text" : uiScriptLocale.CREATE_MODERN_W_TITLE, "color" : COLOR_TEXT},

				## Subclasses Box (Ekol Tanıtımı)
				{
					"name" : "subclass_box", "type" : "bar",
					"x" : 12, "y" : 48,
					"width" : RIGHT_PANEL_W - 24, "height" : 82,
					"color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "subclass1_name", "type" : "text", "x" : 8, "y" : 6, "text" : uiScriptLocale.CREATE_MODERN_W_S1, "color" : COLOR_ACCENT},
						{"name" : "subclass1_desc", "type" : "text", "fontsize" : "SMALL", "x" : 8, "y" : 22, "text" : uiScriptLocale.CREATE_MODERN_W_D1, "color" : COLOR_TEXT},
						{"name" : "subclass_sep", "type" : "line", "x" : 8, "y" : 42, "width" : RIGHT_PANEL_W - 40, "height" : 0, "color" : COLOR_LINE},
						{"name" : "subclass2_name", "type" : "text", "x" : 8, "y" : 46, "text" : uiScriptLocale.CREATE_MODERN_W_S2, "color" : COLOR_ACCENT},
						{"name" : "subclass2_desc", "type" : "text", "fontsize" : "SMALL", "x" : 8, "y" : 62, "text" : uiScriptLocale.CREATE_MODERN_W_D2, "color" : COLOR_TEXT},
					),
				},

				## Lore & Description Board (Preserves original text_board & pagination)
				{
					"name" : "text_board", "type" : "bar",
					"x" : 12, "y" : 136,
					"width" : RIGHT_PANEL_W - 24, "height" : 102,
					"color" : 0xFF0A110F,
					"children" :
					(
						{
							"name" : "prev_button", "type" : "button",
							"x" : RIGHT_PANEL_W - 24 - 100, "y" : 78, "text" : "<",
							"default_image" : MODERN_UI + "system_43x21_secondary_default.tga",
							"over_image" : MODERN_UI + "system_43x21_secondary_hover.tga",
							"down_image" : MODERN_UI + "system_43x21_primary_default.tga",
						},
						{
							"name" : "next_button", "type" : "button",
							"x" : RIGHT_PANEL_W - 24 - 52, "y" : 78, "text" : ">",
							"default_image" : MODERN_UI + "system_43x21_secondary_default.tga",
							"over_image" : MODERN_UI + "system_43x21_secondary_hover.tga",
							"down_image" : MODERN_UI + "system_43x21_primary_default.tga",
						},
						{"name" : "right_line", "type" : "line", "x" : RIGHT_PANEL_W - 25, "y" : 0, "width" : 0, "height" : 102, "color" : COLOR_BORDER},
						{"name" : "bottom_line", "type" : "line", "x" : 0, "y" : 101, "width" : RIGHT_PANEL_W - 24, "height" : 0, "color" : COLOR_BORDER},
						{"name" : "left_line", "type" : "line", "x" : 0, "y" : 0, "width" : 0, "height" : 102, "color" : COLOR_BORDER},
						{"name" : "top_line", "type" : "line", "x" : 0, "y" : 0, "width" : RIGHT_PANEL_W - 24, "height" : 0, "color" : COLOR_BORDER},
					),
				},

				## Stats Section
				{"name" : "StatsCaption", "type" : "text", "x" : 14, "y" : 244, "text" : uiScriptLocale.CREATE_MODERN_STATS, "color" : COLOR_MUTED},

				# HTH (Canlılık / CON)
				{"name" : "hth_icon", "style" : ("not_pick",), "type" : "expanded_image", "x" : 12, "y" : 261, "x_scale" : 0.75, "y_scale" : 0.75, "image" : MODERN_UI + "stat_hth.tga"},
				{"name" : "hth", "type" : "text", "x" : 38, "y" : 264, "text" : uiScriptLocale.CREATE_HP, "color" : COLOR_TEXT},
				{"name" : "hth_gauge", "type" : "stat_gauge", "x" : 76, "y" : 266, "width" : 166, "color" : "red"},
				{
					"name" : "hth_slot", "type" : "bar", "x" : 252, "y" : 263, "width" : 28, "height" : 16, "color" : 0xFF0A110F,
					"children" : ({"name" : "hth_value", "type" : "text", "x" : 0, "y" : 1, "all_align" : "center", "text" : "99", "color" : COLOR_TEXT},),
				},

				# INT (Zeka / SP)
				{"name" : "int_icon", "style" : ("not_pick",), "type" : "expanded_image", "x" : 12, "y" : 283, "x_scale" : 0.75, "y_scale" : 0.75, "image" : MODERN_UI + "stat_int.tga"},
				{"name" : "int", "type" : "text", "x" : 38, "y" : 286, "text" : uiScriptLocale.CREATE_SP, "color" : COLOR_TEXT},
				{"name" : "int_gauge", "type" : "stat_gauge", "x" : 76, "y" : 288, "width" : 166, "color" : "blue"},
				{
					"name" : "int_slot", "type" : "bar", "x" : 252, "y" : 285, "width" : 28, "height" : 16, "color" : 0xFF0A110F,
					"children" : ({"name" : "int_value", "type" : "text", "x" : 0, "y" : 1, "all_align" : "center", "text" : "99", "color" : COLOR_TEXT},),
				},

				# STR (Güç / ATT)
				{"name" : "str_icon", "style" : ("not_pick",), "type" : "expanded_image", "x" : 12, "y" : 305, "x_scale" : 0.75, "y_scale" : 0.75, "image" : MODERN_UI + "stat_str.tga"},
				{"name" : "str", "type" : "text", "x" : 38, "y" : 308, "text" : uiScriptLocale.CREATE_ATT_GRADE, "color" : COLOR_TEXT},
				{"name" : "str_gauge", "type" : "stat_gauge", "x" : 76, "y" : 310, "width" : 166, "color" : "yellow"},
				{
					"name" : "str_slot", "type" : "bar", "x" : 252, "y" : 307, "width" : 28, "height" : 16, "color" : 0xFF0A110F,
					"children" : ({"name" : "str_value", "type" : "text", "x" : 0, "y" : 1, "all_align" : "center", "text" : "99", "color" : COLOR_TEXT},),
				},

				# DEX (Çeviklik)
				{"name" : "dex_icon", "style" : ("not_pick",), "type" : "expanded_image", "x" : 12, "y" : 327, "x_scale" : 0.75, "y_scale" : 0.75, "image" : MODERN_UI + "stat_dex.tga"},
				{"name" : "dex", "type" : "text", "x" : 38, "y" : 330, "text" : uiScriptLocale.CREATE_DEX_GRADE, "color" : COLOR_TEXT},
				{"name" : "dex_gauge", "type" : "stat_gauge", "x" : 76, "y" : 332, "width" : 166, "color" : "jade"},
				{
					"name" : "dex_slot", "type" : "bar", "x" : 252, "y" : 329, "width" : 28, "height" : 16, "color" : 0xFF0A110F,
					"children" : ({"name" : "dex_value", "type" : "text", "x" : 0, "y" : 1, "all_align" : "center", "text" : "99", "color" : COLOR_TEXT},),
				},

				## Stat buttons (Hidden for compatibility)
				{"name" : "hth_button", "type" : "button", "x" : -100, "y" : -100, "default_image" : "d:/ymir work/ui/game/windows/btn_plus_up.sub"},
				{"name" : "int_button", "type" : "button", "x" : -100, "y" : -100, "default_image" : "d:/ymir work/ui/game/windows/btn_plus_up.sub"},
				{"name" : "str_button", "type" : "button", "x" : -100, "y" : -100, "default_image" : "d:/ymir work/ui/game/windows/btn_plus_up.sub"},
				{"name" : "dex_button", "type" : "button", "x" : -100, "y" : -100, "default_image" : "d:/ymir work/ui/game/windows/btn_plus_up.sub"},

				## Character Name Input & Live Validation
				{"name" : "NameInputCaption", "type" : "text", "x" : 14, "y" : 356, "text" : uiScriptLocale.CREATE_MODERN_NAME, "color" : COLOR_MUTED},
				{
					"name" : "character_name_box", "type" : "bar",
					"x" : 12, "y" : 376, "width" : RIGHT_PANEL_W - 24, "height" : 28,
					"color" : COLOR_RAISED,
					"children" :
					(
						{"name" : "character_name_slot", "style" : ("not_pick",), "type" : "bar", "x" : 4, "y" : 3, "width" : RIGHT_PANEL_W - 32, "height" : 22, "color" : 0xFF0A110F},
						{
							"name" : "character_name_value", "type" : "editline",
							"x" : 10, "y" : 6, "width" : RIGHT_PANEL_W - 48, "height" : 18,
							"input_limit" : 12, "color" : COLOR_TEXT,
						},
					),
				},
				## Live Validation Status Helper
				{"name" : "name_validation_text", "type" : "text", "x" : 14, "y" : 410, "text" : uiScriptLocale.CREATE_MODERN_NAME_HINT, "color" : COLOR_MUTED},

				## Action Buttons
				{
					"name" : "create_button", "type" : "button",
					"x" : 12, "y" : RIGHT_PANEL_H - 96,
					"text" : uiScriptLocale.CREATE_MODERN_CREATE, "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "primary_large_default.tga",
					"over_image" : MODERN + "primary_large_hover.tga",
					"down_image" : MODERN + "primary_large_pressed.tga",
					"disable_image" : MODERN + "primary_large_disabled.tga",
				},
				{
					"name" : "cancel_button", "type" : "button",
					"x" : 12, "y" : RIGHT_PANEL_H - 46,
					"text" : uiScriptLocale.CREATE_MODERN_CANCEL, "text_color" : COLOR_TEXT,
					"default_image" : MODERN + "secondary_middle_default.tga",
					"over_image" : MODERN + "secondary_middle_hover.tga",
					"down_image" : MODERN + "secondary_middle_pressed.tga",
					"disable_image" : MODERN + "secondary_middle_disabled.tga",
				},
			),
		},

		## Legacy Name Images (Bound for alpha fade compatibility in introcreate.py)
		{
			"name" : "name_warrior", "type" : "image",
			"x" : -200, "y" : -200, "image" : LOCALE_PATH + "class_warrior.tga",
		},
		{
			"name" : "name_assassin", "type" : "image",
			"x" : -200, "y" : -200, "image" : LOCALE_PATH + "class_assassin.tga",
		},
		{
			"name" : "name_sura", "type" : "image",
			"x" : -200, "y" : -200, "image" : LOCALE_PATH + "class_sura.tga",
		},
		{
			"name" : "name_shaman", "type" : "image",
			"x" : -200, "y" : -200, "image" : LOCALE_PATH + "class_shaman.tga",
		},

		## ========================================================
		## CENTER CAROUSEL ROTATION ARROWS
		## ========================================================
		{
			"name" : "left_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 - 80, "y" : SCREEN_HEIGHT - 48,
			"text" : "<", "text_color" : 0xFFEEF2EC,
			"default_image" : "d:/ymir work/ui/modern/secondary_compact_default.tga",
			"over_image" : "d:/ymir work/ui/modern/secondary_compact_hover.tga",
			"down_image" : "d:/ymir work/ui/modern/secondary_compact_pressed.tga",
		},
		{
			"name" : "right_button", "type" : "button",
			"x" : SCREEN_WIDTH // 2 + 8, "y" : SCREEN_HEIGHT - 48,
			"text" : ">", "text_color" : 0xFFEEF2EC,
			"default_image" : "d:/ymir work/ui/modern/secondary_compact_default.tga",
			"over_image" : "d:/ymir work/ui/modern/secondary_compact_hover.tga",
			"down_image" : "d:/ymir work/ui/modern/secondary_compact_pressed.tga",
		},
	),
}
