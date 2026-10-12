import uiScriptLocale

window = {
	"name" : "BlockDropListWindow",

	"x" : SCREEN_WIDTH - 631,
	"y" : SCREEN_HEIGHT - 400 - 50,

	"style" : ("movable", "float",),

	"width" : 235,
	"height" : 370,

	"children" :
	(

		{
			"name" : "board",
			"type" : "board_with_titlebar",

			"x" : 0,
			"y" : 0,

			"width" : 235,
			"height" : 370,
			"title" : "Lootfilter",
		},
		
	)
}
import uimodern as uimodern
uimodern.ModernizeSystemLayout(window)
