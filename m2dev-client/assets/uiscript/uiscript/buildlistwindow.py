import uiScriptLocale

window = {
	"name" : "BlockDropListWindow",

	"x" : SCREEN_WIDTH - 231,
	"y" : SCREEN_HEIGHT - 400 - 50,

	"style" : ("movable", "float",),

	"width" : 231,
	"height" : 300,

	"children" :
	(

		{
			"name" : "board",
			"type" : "board_with_titlebar",

			"x" : 0,
			"y" : 0,

			"width" : 231,
			"height" : 300,
			"title" : uiScriptLocale.BUILD_LIST_TITLE,
		},

		{
			"name" : "ScrollBar",
			"type" : "scrollbar",

			"x" : 27,
			"y" : 40,
			"size" : 220,
			"horizontal_align" : "right",
		},

		{
			"name" : "load",
			"type" : "button",

			"x" : 25,
			"y" : 265,

			"width" : 61,
			"height" : 21,

			"text" : uiScriptLocale.BUILD_LIST_BUTTON_LOAD,

			"default_image" : "d:/ymir work/ui/public/middle_button_01.sub",
			"over_image" : "d:/ymir work/ui/public/middle_button_02.sub",
			"down_image" : "d:/ymir work/ui/public/middle_button_03.sub",
		},
		
		{
			"name" : "delete",
			"type" : "button",

			"x" : 86,
			"y" : 265,

			"width" : 61,
			"height" : 21,

			"text" : uiScriptLocale.BUILD_LIST_BUTTON_DELETE,

			"default_image" : "d:/ymir work/ui/public/middle_button_01.sub",
			"over_image" : "d:/ymir work/ui/public/middle_button_02.sub",
			"down_image" : "d:/ymir work/ui/public/middle_button_03.sub",
		},
		
		{
			"name" : "share",
			"type" : "button",

			"x" : 147,
			"y" : 265,

			"width" : 61,
			"height" : 21,

			"text" : uiScriptLocale.BUILD_LIST_BUTTON_SHARE,

			"default_image" : "d:/ymir work/ui/public/middle_button_01.sub",
			"over_image" : "d:/ymir work/ui/public/middle_button_02.sub",
			"down_image" : "d:/ymir work/ui/public/middle_button_03.sub",
		},
	)
}
import uimodern as uimodern
uimodern.ModernizeSystemLayout(window)
