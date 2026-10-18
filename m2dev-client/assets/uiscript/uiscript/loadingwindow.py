import uiScriptLocale

window = {
	"name" : "LoginWindow",
	"style" : ("movable", "ltr",),

	"x" : 0,
	"y" : 0,

	"width" : SCREEN_WIDTH,
	"height" : SCREEN_HEIGHT,

	"children" :
	(
		## Fullscreen Background Image
		{
			"name" : "BackGround",
			"type" : "expanded_image",

			"x" : 0,
			"y" : 0,

			"image" : "d:/ymir work/ui/intro/pattern/Line_Pattern.tga",

			"x_scale" : float(SCREEN_WIDTH) / 800.0,
			"y_scale" : float(SCREEN_HEIGHT) / 600.0,
		},

		## Top Header Bar
		{
			"name" : "TopBar",
			"type" : "bar",

			"x" : 0,
			"y" : 0,

			"width" : SCREEN_WIDTH,
			"height" : 52,
			"color" : 0xB00D1117,

			"children" :
			(
				{
					"name" : "LogoImage",
					"type" : "expanded_image",
					"x" : 20,
					"y" : 6,
					"x_scale" : 0.625,
					"y_scale" : 0.625,
					"image" : "d:/ymir work/ui/modern/rokin2_logo.tga",
				},
				{
					"name" : "ServerTitle",
					"type" : "text",
					"x" : 72,
					"y" : 10,
					"text" : "ROKIN2",
					"fontsize" : "LARGE",
					"r" : 0.95,
					"g" : 0.82,
					"b" : 0.43,
				},
				{
					"name" : "ServerSubtitle",
					"type" : "text",
					"x" : 72,
					"y" : 28,
					"text" : getattr(uiScriptLocale, "LOGIN_MODERN_TAGLINE", "PvE"),
					"r" : 0.65,
					"g" : 0.70,
					"b" : 0.78,
				},
				{
					"name" : "MapNameText",
					"type" : "text",
					"x" : SCREEN_WIDTH - 24,
					"y" : 16,
					"text" : "",
					"fontsize" : "LARGE",
					"text_horizontal_align" : "right",
					"r" : 0.95,
					"g" : 0.93,
					"b" : 0.89,
				},
			),
		},

		## Bottom Overlay Bar
		{
			"name" : "BottomBar",
			"type" : "bar",

			"x" : 0,
			"y" : SCREEN_HEIGHT - 120,

			"width" : SCREEN_WIDTH,
			"height" : 120,
			"color" : 0xD80D1117,

			"children" :
			(
				{
					"name" : "TipTitle",
					"type" : "text",
					"x" : float(SCREEN_WIDTH) / 2,
					"y" : 10,
					"text_horizontal_align" : "center",
					"text" : "[ TIP ]",
					"r" : 0.88,
					"g" : 0.75,
					"b" : 0.43,
				},
				{
					"name" : "TipText",
					"type" : "text",
					"x" : float(SCREEN_WIDTH) / 2,
					"y" : 28,
					"text_horizontal_align" : "center",
					"text" : "",
					"r" : 0.90,
					"g" : 0.92,
					"b" : 0.95,
				},
				{
					"name" : "GageBoard",
					"type" : "window",
					"style" : ("ltr",),
					"x" : float(SCREEN_WIDTH) / 2.0 - 203,
					"y" : 52,
					"width" : 406,
					"height" : 60,

					"children" :
					(
						{
							"name" : "ProgressStepText",
							"type" : "text",
							"x" : 70,
							"y" : 2,
							"text" : "",
							"r" : 0.75,
							"g" : 0.78,
							"b" : 0.84,
						},
						{
							"name" : "ProgressPercentText",
							"type" : "text",
							"x" : 406,
							"y" : 2,
							"text_horizontal_align" : "right",
							"text" : "0%",
							"r" : 0.88,
							"g" : 0.75,
							"b" : 0.43,
						},
						{
							"name" : "BackGageAni",
							"type" : "ani_image",
							"x" : 0,
							"y" : 0,
							"delay" : 1,
							"images" :
							(
								"d:/ymir work/ui/intro/loading/00.sub",
								"d:/ymir work/ui/intro/loading/01.sub",
								"d:/ymir work/ui/intro/loading/02.sub",
								"d:/ymir work/ui/intro/loading/03.sub",
								"d:/ymir work/ui/intro/loading/04.sub",
								"d:/ymir work/ui/intro/loading/05.sub",
								"d:/ymir work/ui/intro/loading/06.sub",
								"d:/ymir work/ui/intro/loading/07.sub",
								"d:/ymir work/ui/intro/loading/08.sub",
								"d:/ymir work/ui/intro/loading/09.sub",
								"d:/ymir work/ui/intro/loading/10.sub",
								"d:/ymir work/ui/intro/loading/11.sub",
								"d:/ymir work/ui/intro/loading/12.sub",
								"d:/ymir work/ui/intro/loading/13.sub",
								"d:/ymir work/ui/intro/loading/14.sub",
								"d:/ymir work/ui/intro/loading/15.sub",
								"d:/ymir work/ui/intro/loading/16.sub",
								"d:/ymir work/ui/intro/loading/17.sub",
								"d:/ymir work/ui/intro/loading/18.sub",
								"d:/ymir work/ui/intro/loading/19.sub",
								"d:/ymir work/ui/intro/loading/20.sub",
								"d:/ymir work/ui/intro/loading/21.sub",
								"d:/ymir work/ui/intro/loading/22.sub",
								"d:/ymir work/ui/intro/loading/23.sub",
							)
						},
						{
							"name" : "BackGage",
							"type" : "expanded_image",
							"x" : 70,
							"y" : 20,
							"image" : "d:/ymir work/ui/intro/loading/gauge_empty.sub",
						},
						{
							"name" : "FullGage",
							"type" : "expanded_image",
							"x" : 70,
							"y" : 20,
							"image" : "d:/ymir work/ui/intro/loading/gauge_full.sub",
						},
					),
				},
			),
		},

		{ 
			"name":"ErrorMessage", 
			"type":"text", "x":10, "y":60, 
			"text": uiScriptLocale.LOAD_ERROR, 
		},
	),
}
