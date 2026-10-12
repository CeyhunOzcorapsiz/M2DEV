import uiScriptLocale

SMALL_VALUE_FILE = "d:/ymir work/ui/public/Parameter_Slot_00.sub"
MIDDLE_VALUE_FILE = "d:/ymir work/ui/public/Parameter_Slot_01.sub"
LARGE_VALUE_FILE = "d:/ymir work/ui/public/Parameter_Slot_03.sub"
ICON_SLOT_FILE = "d:/ymir work/ui/public/Slot_Base.sub"
FACE_SLOT_FILE = "d:/ymir work/ui/game/windows/box_face.sub"
ROOT_PATH = "d:/ymir work/ui/game/windows/"

LOCALE_PATH = uiScriptLocale.WINDOWS_PATH
TAB_PATH = "d:/ymir work/ui/game/windows/paragon_system/"

window = {
	"name" : "CharacterWindow",
	"style" : ("movable", "float",),

	"x" : 24,
	"y" : (SCREEN_HEIGHT - 37 - 181) / 2,

	"width" : 253,
	"height" : 181+24,

	"children" :
	(
		{
			"name" : "board",
			"type" : "board",
			"style" : ("attach",),

			"x" : 0,
			"y" : 0,

			"width" : 253,
			"height" : 181+24,

			"children" :
			(
				{
					"name" : "Offensive_TitleBar",
					"type" : "titlebar",
					"style" : ("attach",),

					"x" : 5,
					"y" : 7,

					"width" : 244,
					"color" : "red",

					"children" :
					(
						{ "name":"TitleName", "type":"text", "x":0, "y":-1, "text":uiScriptLocale.PARAGON_OFFENSIVE, "all_align":"center" },
					),
				},
				{
					"name" : "Defensive_TitleBar",
					"type" : "titlebar",
					"style" : ("attach",),

					"x" : 5,
					"y" : 7,

					"width" : 244,
					"color" : "red",

					"children" :
					(
						{ "name":"TitleName", "type":"text", "x":0, "y":-1, "text":uiScriptLocale.PARAGON_DEFENSIVE, "all_align":"center" },
					),
				},
				{
					"name" : "Special_TitleBar",
					"type" : "titlebar",
					"style" : ("attach",),

					"x" : 5,
					"y" : 7,

					"width" : 244,
					"color" : "red",

					"children" :
					(
						{ "name":"TitleName", "type":"text", "x":0, "y":-1, "text":uiScriptLocale.PARAGON_SPECIAL, "all_align":"center" },
					),
				},

				## Tab Area
				{
					"name" : "TabControl",
					"type" : "window",

					"x" : 0,
					"y" : 148 + 24,

					"width" : 250,
					"height" : 31,

					"children" :
					(
						## Tab
						{
							"name" : "Tab_01",
							"type" : "image",

							"x" : 0,
							"y" : 0,

							"width" : 250,
							"height" : 31,

							"image" : TAB_PATH+"tab_1.sub",
						},
						{
							"name" : "Tab_02",
							"type" : "image",

							"x" : 0,
							"y" : 0,

							"width" : 250,
							"height" : 31,

							"image" : TAB_PATH+"tab_2.sub",
						},
						{
							"name" : "Tab_03",
							"type" : "image",

							"x" : 0,
							"y" : 0,

							"width" : 250,
							"height" : 31,

							"image" : TAB_PATH+"tab_3.sub",
						},
						{
							"name" : "Tab_04",
							"type" : "image",

							"x" : 0,
							"y" : 0,

							"width" : 250,
							"height" : 31,

							"image" : TAB_PATH+"tab_4.sub",
						},
						## RadioButton
						{
							"name" : "Tab_Button_01",
							"type" : "radio_button",

							"x" : 6,
							"y" : 5,

							"width" : 53,
							"height" : 27,
						},
						{
							"name" : "Tab_Button_02",
							"type" : "radio_button",

							"x" : 61,
							"y" : 5,

							"width" : 67,
							"height" : 27,
						},
						{
							"name" : "Tab_Button_03",
							"type" : "radio_button",

							"x" : 130,
							"y" : 5,

							"width" : 61,
							"height" : 27,
						},
						{
							"name" : "Tab_Button_04",
							"type" : "radio_button",

							"x" : 192,
							"y" : 5,

							"width" : 55,
							"height" : 27,
						},
					),
				},

				## Page Area
				{
					"name" : "Base_Page",
					"type" : "window",
					"style" : ("attach",),

					"x" : 0,
					"y" : 0,

					"width" : 250,
					"height" : 150,

					"children" :
					(

						## Title Area
						{
							"name" : "Base_TitleBar", "type" : "titlebar", "style" : ("attach",), "x" : 5, "y" : 7, "width" : 244, "color" : "red",
							"children" :
							(
								{ "name" : "TitleName", "type":"text", "x":0, "y":-1, "text":uiScriptLocale.PARAGON_BASE, "all_align":"center" },
							),
						},

			
						## 기본 능력
						{
							"name":"Status_Standard", "type":"window", "x":25, "y":25, "width":200, "height":150,
							"children" :
							(
								## 기본 능력 제목
								{ "name":"Character_Bar_01", "type":"horizontalbar", "x":8, "y":8, "width":189, },
								# { "name":"Character_Bar_01_Text", "type" : "image", "x" : 13, "y" : 9, "image" : LOCALE_PATH+"label_std.sub", },
								
								## 능력 수련 수치
								{ 
									"name":"Status_Plus_Label", 
									"type":"image", 
									"x":120, "y":11, 
									"image":LOCALE_PATH+"label_uppt.sub", 
									
									"children" :
									(
										{ "name":"ParagonSkillPoint0", "type":"text", "x":62, "y":0, "text":"99", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},

								## 기본 능력 아이템 리스트
								# {"name":"Status_Standard_ItemList1", "type" : "image", "x":17, "y":31, "image" : LOCALE_PATH+"label_std_item1.sub", },
								# {"name":"Status_Standard_ItemList2", "type" : "image", "x":100, "y":30, "image" : LOCALE_PATH+"label_std_item2.sub", },

								## HTH
								{
									"name":"HTH_Label", "type":"window", "x":50, "y":32, "width":60, "height":20,
									"children" :
									(
										{ "name":"HTH_Name", "type":"text", "x":-15, "y":3, "text":"VIT", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"HTH_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"HTH_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"HTH_Plus", "type" : "button", "x":41, "y":3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									),
								},
								## INT
								{
									"name":"INT_Label", "type":"window", "x":50, "y":32+23, "width":60, "height":20,
									"children" :
									(
										{ "name":"INT_Name", "type":"text", "x":-15, "y":3, "text":"INT", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"INT_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"INT_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"INT_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## STR
								{
									"name":"STR_Label", "type":"window", "x":50, "y":32+23*2, "width":60, "height":20,
									"children" :
									(
										{ "name":"STR_Name", "type":"text", "x":-15, "y":3, "text":"STR", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"STR_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"STR_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"STR_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## DEX
								{
									"name":"DEX_Label", "type":"window", "x":50, "y":32+23*3, "width":60, "height":20, 
									"children" :
									(
										{ "name":"DEX_Name", "type":"text", "x":-15, "y":3, "text":"DEX", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"DEX_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"DEX_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"DEX_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},

								{ "name":"HTH_Minus", "type" : "button", "x":9, "y":35, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"INT_Minus", "type" : "button", "x":9, "y":35+23, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"STR_Minus", "type" : "button", "x":9, "y":35+23*2, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"DEX_Minus", "type" : "button", "x":9, "y":35+23*3, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },

								####

								## HP
								{
									"name":"HTH_Label", "type":"window", "x":105, "y":32, "width":50, "height":20,
									"children" :
									(
										{ "name":"HTH_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"HTH_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## SP
								{
									"name":"INT_Label", "type":"window", "x":105, "y":32+23, "width":50, "height":20, 
									"children" :
									(
										{ "name":"INT_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"INT_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
								## ATT
								{
									"name":"STR_Label", "type":"window", "x":105, "y":32+23*2, "width":50, "height":20, 
									"children" :
									(
										{ "name":"STR_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"STR_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## DEF
								{
									"name":"DEX_Label", "type":"window", "x":105, "y":32+23*3, "width":50, "height":20, 
									"children" :
									(
										{ "name":"DEX_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"DEX_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
							),
						},
					),
				},
				{
					"name" : "Offensive_Page",
					"type" : "window",
					"style" : ("attach",),

					"x" : 0,
					"y" : 0,

					"width" : 250,
					"height" : 150,

					"children" :
					(

						## Title Area
						{
							"name" : "Offensive_TitleBar", "type" : "titlebar", "style" : ("attach",), "x" : 5, "y" : 7, "width" : 244, "color" : "red",
							"children" :
							(
								{ "name" : "TitleName", "type":"text", "x":0, "y":-1, "text":uiScriptLocale.PARAGON_OFFENSIVE, "all_align":"center" },
							),
						},

			
						## 기본 능력
						{
							"name":"Status_Standard", "type":"window", "x":25, "y":25, "width":200, "height":150,
							"children" :
							(
								## 기본 능력 제목
								{ "name":"Character_Bar_01", "type":"horizontalbar", "x":8, "y":8, "width":189, },
								# { "name":"Character_Bar_01_Text", "type" : "image", "x" : 13, "y" : 9, "image" : LOCALE_PATH+"label_std.sub", },
								
								## 능력 수련 수치
								{ 
									"name":"Status_Plus_Label", 
									"type":"image", 
									"x":120, "y":11, 
									"image":LOCALE_PATH+"label_uppt.sub", 
									
									"children" :
									(
										{ "name":"ParagonSkillPoint1", "type":"text", "x":62, "y":0, "text":"99", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},

								## 기본 능력 아이템 리스트
								# {"name":"Status_Standard_ItemList1", "type" : "image", "x":17, "y":31, "image" : LOCALE_PATH+"label_std_item1.sub", },
								# {"name":"Status_Standard_ItemList2", "type" : "image", "x":100, "y":30, "image" : LOCALE_PATH+"label_std_item2.sub", },

								## AW
								{
									"name":"AW_Label", "type":"window", "x":50, "y":32, "width":60, "height":20,
									"children" :
									(
										{ "name":"AW_Name", "type":"text", "x":-15, "y":3, "text":"AW", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"AW_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"AW_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"AW_Plus", "type" : "button", "x":41, "y":3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									),
								},
								## MK
								{
									"name":"MK_Label", "type":"window", "x":50, "y":32+23, "width":60, "height":20,
									"children" :
									(
										{ "name":"MK_Name", "type":"text", "x":-15, "y":3, "text":"MK", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"MK_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"MK_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"MK_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## CRIT
								{
									"name":"CRIT_Label", "type":"window", "x":50, "y":32+23*2, "width":60, "height":20,
									"children" :
									(
										{ "name":"CRIT_Name", "type":"text", "x":-12, "y":3, "text":"KRIT", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"CRIT_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"CRIT_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"CRIT_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## DB
								{
									"name":"DB_Label", "type":"window", "x":50, "y":32+23*3, "width":60, "height":20, 
									"children" :
									(
										{ "name":"DB_Name", "type":"text", "x":-15, "y":3, "text":"DB", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"DB_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"DB_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"DB_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},

								{ "name":"AW_Minus", "type" : "button", "x":9, "y":35, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"MK_Minus", "type" : "button", "x":9, "y":35+23, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"CRIT_Minus", "type" : "button", "x":9, "y":35+23*2, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"DB_Minus", "type" : "button", "x":9, "y":35+23*3, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },

								####

								## HP
								{
									"name":"AW_Label", "type":"window", "x":105, "y":32, "width":50, "height":20,
									"children" :
									(
										{ "name":"AW_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"AW_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## SP
								{
									"name":"MK_Label", "type":"window", "x":105, "y":32+23, "width":50, "height":20, 
									"children" :
									(
										{ "name":"MK_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"MK_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
								## ATT
								{
									"name":"CRIT_Label", "type":"window", "x":105, "y":32+23*2, "width":50, "height":20, 
									"children" :
									(
										{ "name":"CRIT_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"CRIT_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## DEF
								{
									"name":"DB_Label", "type":"window", "x":105, "y":32+23*3, "width":50, "height":20, 
									"children" :
									(
										{ "name":"DB_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"DB_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
							),
						},
					),
				},
				{
					"name" : "Defensive_Page",
					"type" : "window",
					"style" : ("attach",),

					"x" : 0,
					"y" : 0,

					"width" : 250,
					"height" : 150,

					"children" :
					(		
						## Title Area
						{
							"name" : "Defensive_TitleBar", "type" : "titlebar", "style" : ("attach",), "x" : 5, "y" : 7, "width" : 244, "color" : "red",
							"children" :
							(
								{ "name" : "TitleName", "type":"text", "x":0, "y":-1, "text":uiScriptLocale.PARAGON_DEFENSIVE, "all_align":"center" },
							),
						},	
						
						## 기본 능력
						{
							"name":"Status_Standard", "type":"window", "x":25, "y":25, "width":200, "height":150,
							"children" :
							(
								## 기본 능력 제목
								{ "name":"Character_Bar_01", "type":"horizontalbar", "x":8, "y":8, "width":189, },
								# { "name":"Character_Bar_01_Text", "type" : "image", "x" : 13, "y" : 9, "image" : LOCALE_PATH+"label_std.sub", },
								
								## 능력 수련 수치
								{ 
									"name":"Status_Plus_Label", 
									"type":"image", 
									"x":120, "y":11, 
									"image":LOCALE_PATH+"label_uppt.sub", 
									
									"children" :
									(
										{ "name":"ParagonSkillPoint2", "type":"text", "x":62, "y":0, "text":"99", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},

								## 기본 능력 아이템 리스트
								# {"name":"Status_Standard_ItemList1", "type" : "image", "x":17, "y":31, "image" : LOCALE_PATH+"label_std_item1.sub", },
								# {"name":"Status_Standard_ItemList2", "type" : "image", "x":100, "y":30, "image" : LOCALE_PATH+"label_std_item2.sub", },

								## DEF
								{
									"name":"_DEF_Label", "type":"window", "x":50, "y":32, "width":60, "height":20,
									"children" :
									(
										{ "name":"_DEF_Name", "type":"text", "x":-15, "y":3, "text":"DEF", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"_DEF_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"_DEF_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"_DEF_Plus", "type" : "button", "x":41, "y":3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									),
								},
								## TP
								{
									"name":"TP_Label", "type":"window", "x":50, "y":32+23, "width":60, "height":20,
									"children" :
									(
										{ "name":"TP_Name", "type":"text", "x":-15, "y":3, "text":"TP", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"TP_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"TP_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"TP_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## MDEF
								{
									"name":"MDEF_Label", "type":"window", "x":50, "y":32+23*2, "width":60, "height":20,
									"children" :
									(
										{ "name":"MDEF_Name", "type":"text", "x":-12, "y":3, "text":"MDEF", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"MDEF_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"MDEF_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"MDEF_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## DB
								{
									"name":"TPR_Label", "type":"window", "x":50, "y":32+23*3, "width":60, "height":20, 
									"children" :
									(
										{ "name":"TPR_Name", "type":"text", "x":-15, "y":3, "text":"TPR", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"TPR_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"TPR_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"TPR_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},

								{ "name":"_DEF_Minus", "type" : "button", "x":9, "y":35, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"TP_Minus", "type" : "button", "x":9, "y":35+23, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"MDEF_Minus", "type" : "button", "x":9, "y":35+23*2, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"TPR_Minus", "type" : "button", "x":9, "y":35+23*3, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },

								####

								## HP
								{
									"name":"DEF_Label", "type":"window", "x":105, "y":32, "width":50, "height":20,
									"children" :
									(
										{ "name":"DEF_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"DEF_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## SP
								{
									"name":"TP_Label", "type":"window", "x":105, "y":32+23, "width":50, "height":20, 
									"children" :
									(
										{ "name":"TP_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"TP_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
								## ATT
								{
									"name":"MDEF_Label", "type":"window", "x":105, "y":32+23*2, "width":50, "height":20, 
									"children" :
									(
										{ "name":"MDEF_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"MDEF_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## DEF
								{
									"name":"TPR_Label", "type":"window", "x":105, "y":32+23*3, "width":50, "height":20, 
									"children" :
									(
										{ "name":"TPR_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"TPR_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
							),
						},
					),
				},
				{
					"name" : "Special_Page",
					"type" : "window",
					"style" : ("attach",),

					"x" : 0,
					"y" : 0,

					"width" : 250,
					"height" : 150,

					"children" :
					(
						## Title Area
						{
							"name" : "Special_TitleBar", "type" : "titlebar", "style" : ("attach",), "x" : 5, "y" : 7, "width" : 244, "color" : "red",
							"children" :
							(
								{ "name" : "TitleName", "type":"text", "x":0, "y":-1, "text":uiScriptLocale.PARAGON_SPECIAL, "all_align":"center" },
							),
						},					
						## 기본 능력
						{
							"name":"Status_Standard", "type":"window", "x":25, "y":25, "width":200, "height":150,
							"children" :
							(
								## 기본 능력 제목
								{ "name":"Character_Bar_01", "type":"horizontalbar", "x":8, "y":8, "width":189, },
								# { "name":"Character_Bar_01_Text", "type" : "image", "x" : 13, "y" : 9, "image" : LOCALE_PATH+"label_std.sub", },
								
								## 능력 수련 수치
								{ 
									"name":"Status_Plus_Label", 
									"type":"image", 
									"x":120, "y":11, 
									"image":LOCALE_PATH+"label_uppt.sub", 
									
									"children" :
									(
										{ "name":"ParagonSkillPoint3", "type":"text", "x":62, "y":0, "text":"99", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},

								## 기본 능력 아이템 리스트
								# {"name":"Status_Standard_ItemList1", "type" : "image", "x":17, "y":31, "image" : LOCALE_PATH+"label_std_item1.sub", },
								# {"name":"Status_Standard_ItemList2", "type" : "image", "x":100, "y":30, "image" : LOCALE_PATH+"label_std_item2.sub", },

								## LGS
								{
									"name":"LGS_Label", "type":"window", "x":50, "y":32, "width":60, "height":20,
									"children" :
									(
										{ "name":"LGS_Name", "type":"text", "x":-15, "y":3, "text":"LGS", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"LGS_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"LGS_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"LGS_Plus", "type" : "button", "x":41, "y":3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									),
								},
								## EXP
								{
									"name":"EXP_Label", "type":"window", "x":50, "y":32+23, "width":60, "height":20,
									"children" :
									(
										{ "name":"EXP_Name", "type":"text", "x":-15, "y":3, "text":"EXP", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"EXP_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"EXP_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"EXP_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## YANG
								{
									"name":"YANG_Label", "type":"window", "x":50, "y":32+23*2, "width":60, "height":20,
									"children" :
									(
										{ "name":"YANG_Name", "type":"text", "x":-15, "y":3, "text":"YNG", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"YANG_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"YANG_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"YANG_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},
								## DB
								{
									"name":"DROP_Label", "type":"window", "x":50, "y":32+23*3, "width":60, "height":20, 
									"children" :
									(
										{ "name":"DROP_Name", "type":"text", "x":-15, "y":3, "text":"DRP", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"DROP_Slot", "type":"image", "x":0, "y":0, "image":SMALL_VALUE_FILE },
										{ "name":"DROP_Value", "type":"text", "x":20, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
										{ "name":"DROP_Plus", "type" : "button", "x" : 41, "y" : 3, "default_image" : ROOT_PATH+"btn_plus_up.sub", "over_image" : ROOT_PATH+"btn_plus_over.sub", "down_image" : ROOT_PATH+"btn_plus_down.sub", },
									)
								},

								{ "name":"LGS_Minus", "type" : "button", "x":9, "y":35, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"EXP_Minus", "type" : "button", "x":9, "y":35+23, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"YANG_Minus", "type" : "button", "x":9, "y":35+23*2, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },
								{ "name":"DROP_Minus", "type" : "button", "x":9, "y":35+23*3, "default_image" : ROOT_PATH+"btn_minus_up.sub", "over_image" : ROOT_PATH+"btn_minus_over.sub", "down_image" : ROOT_PATH+"btn_minus_down.sub", },

								####

								## HP
								{
									"name":"LGS_Label", "type":"window", "x":105, "y":32, "width":50, "height":20,
									"children" :
									(
										{ "name":"LGS_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"LGS_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## SP
								{
									"name":"EXP_Label", "type":"window", "x":105, "y":32+23, "width":50, "height":20, 
									"children" :
									(
										{ "name":"EXP_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"EXP_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
								## ATT
								{
									"name":"YANG_Label", "type":"window", "x":105, "y":32+23*2, "width":50, "height":20, 
									"children" :
									(
										{ "name":"YANG_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"YANG_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									),
								},
								## DEF
								{
									"name":"DROP_Label", "type":"window", "x":105, "y":32+23*3, "width":50, "height":20, 
									"children" :
									(
										{ "name":"DROP_Slot", "type":"image", "x":0, "y":0, "image":LARGE_VALUE_FILE },
										{ "name":"DROP_RealValue", "type":"text", "x":45, "y":3, "text":"999", "r":1.0, "g":1.0, "b":1.0, "a":1.0, "text_horizontal_align":"center" },
									)
								},
							),
						},
					),
				},
				{
                    "name" : "save_build",
                    "type" : "button",
                    "x" : 48,
                    "y" : 148,
                    "default_image" : "d:/ymir work/ui/game/windows/tab_button_large_01.sub",
                    "over_image" : "d:/ymir work/ui/game/windows/tab_button_large_02.sub",
                    "down_image" : "d:/ymir work/ui/game/windows/tab_button_large_03.sub",
                    "tooltip_text" : uiScriptLocale.BUILD_LIST_BUTTON2,
                    "children" :
                    (
                        {
                            "name" : "Inventory_Tab_01_Print",
                            "type" : "text",
                            "x" : 0,
                            "y" : 0,
                            "all_align" : "center",
                            "text" : uiScriptLocale.BUILD_LIST_BUTTON2,
                        },
                    ),
                },
                {
                    "name" : "load_build",
                    "type" : "button",
                    "x" : 141,
                    "y" : 148,
                    "default_image" : "d:/ymir work/ui/game/windows/tab_button_large_01.sub",
                    "over_image" : "d:/ymir work/ui/game/windows/tab_button_large_02.sub",
                    "down_image" : "d:/ymir work/ui/game/windows/tab_button_large_03.sub",
                    "tooltip_text" : uiScriptLocale.BUILD_LIST_BUTTON1,
                    "children" :
                    (
                        {
                            "name" : "Inventory_Tab_02_Print",
                            "type" : "text",
                            "x" : 0,
                            "y" : 0,
                            "all_align" : "center",
                            "text" : uiScriptLocale.BUILD_LIST_BUTTON1,
                        },
                    ),
                },
			),
		},
	),
}

import uimodern as uimodern
uimodern.ModernizeSystemLayout(window)
