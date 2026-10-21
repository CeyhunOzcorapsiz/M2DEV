import uiScriptLocale

# Modern login (Revizyon 09 UI): a translucent side panel over the login art. Element names and
# types used by intrologin.py are kept; the old virtual keyboard is gone (GetChild2 tolerates it).
ROOT_PATH = "d:/ymir work/ui/intro/"
MODERN = "d:/ymir work/ui/modern/"

ID_LIMIT_COUNT = 19
PW_LIMIT_COUNT = 16

def T(key, fallback):
	return getattr(uiScriptLocale, key, fallback)

PANEL_WIDTH = min(420, SCREEN_WIDTH)
CONTENT_X = 48
FORM_W = PANEL_WIDTH - 2 * CONTENT_X
CONTENT_TOP = max(150, (SCREEN_HEIGHT - 330) // 2)

COLOR_PANEL = 0xE60F1715
COLOR_RAISED = 0xFF26372F
COLOR_INPUT = 0xFF0A110F
COLOR_EDGE = 0xFF34483F
COLOR_ACCENT = 0xFFC9A45C
COLOR_TEXT = 0xFFEEF2EC
COLOR_MUTED = 0xFFA9BAB2

def Button(name, x, y, role, size, text, extra=None):
	element = {
		"name" : name, "type" : "button", "x" : x, "y" : y,
		"default_image" : MODERN + "%s_%s_default.tga" % (role, size),
		"over_image" : MODERN + "%s_%s_hover.tga" % (role, size),
		"down_image" : MODERN + "%s_%s_pressed.tga" % (role, size),
		"disable_image" : MODERN + "%s_%s_disabled.tga" % (role, size),
		"text" : text, "text_color" : COLOR_TEXT,
	}
	if extra:
		element.update(extra)
	return element

def InputBox(name, y, children):
	return {
		"name" : name, "type" : "bar", "x" : 0, "y" : y, "width" : FORM_W, "height" : 32, "color" : COLOR_INPUT,
		"children" : (
			{"name" : name + "Edge", "style" : ("not_pick",), "type" : "line", "x" : 0, "y" : 31, "width" : FORM_W, "height" : 0, "color" : COLOR_EDGE},
		) + children,
	}

window = {
	"name" : "LoginWindow",
	"x" : 0, "y" : 0, "width" : SCREEN_WIDTH, "height" : SCREEN_HEIGHT,
	"children" : (
		{
			"name" : "bg1", "type" : "expanded_image", "x" : 0, "y" : 0,
			"x_scale" : float(SCREEN_WIDTH) / 1024.0, "y_scale" : float(SCREEN_HEIGHT) / 768.0,
			"image" : ROOT_PATH + "login/login.sub",
		},
		{"name" : "Shade", "type" : "bar", "x" : 0, "y" : 0, "width" : SCREEN_WIDTH, "height" : SCREEN_HEIGHT, "color" : 0x40000000},
		{
			"name" : "SidePanel", "type" : "bar", "x" : 0, "y" : 0, "width" : PANEL_WIDTH, "height" : SCREEN_HEIGHT, "color" : COLOR_PANEL,
			"children" : (
				{"name" : "SideEdge", "type" : "bar", "x" : PANEL_WIDTH - 2, "y" : 0, "width" : 2, "height" : SCREEN_HEIGHT, "color" : 0x80C9A45C},
				{"name" : "BrandLogo", "type" : "image", "x" : CONTENT_X, "y" : CONTENT_TOP - 112, "image" : MODERN + "rokin2_logo.tga"},
				{"name" : "BrandTitle", "type" : "text", "x" : CONTENT_X + 80, "y" : CONTENT_TOP - 102, "fontsize" : "BRAND", "text" : "ROKIN2", "color" : COLOR_ACCENT},
				{"name" : "BrandTagline", "type" : "text", "x" : CONTENT_X + 80, "y" : CONTENT_TOP - 72, "text" : T("LOGIN_MODERN_TAGLINE", "PvE"), "color" : COLOR_MUTED},
				{"name" : "BrandRule", "type" : "bar", "x" : CONTENT_X, "y" : CONTENT_TOP - 48, "width" : 48, "height" : 2, "color" : COLOR_ACCENT},
				{"name" : "Footer", "type" : "text", "x" : CONTENT_X, "y" : SCREEN_HEIGHT - 34, "text" : T("LOGIN_MODERN_HINT", ""), "color" : COLOR_MUTED},
			),
		},

		## Server chip
		{
			"name" : "ConnectBoard", "type" : "bar",
			"x" : CONTENT_X, "y" : CONTENT_TOP, "width" : FORM_W, "height" : 46, "color" : COLOR_RAISED,
			"children" : (
				{"name" : "ConnectAccent", "type" : "bar", "x" : 0, "y" : 0, "width" : 3, "height" : 46, "color" : COLOR_ACCENT},
				{"name" : "ConnectCaption", "type" : "text", "x" : 14, "y" : 7, "text" : T("LOGIN_MODERN_SERVER", "SERVER"), "color" : COLOR_MUTED},
				{"name" : "ConnectName", "type" : "text", "x" : 14, "y" : 24, "text" : uiScriptLocale.LOGIN_DEFAULT_SERVERADDR, "color" : COLOR_TEXT},
				Button("SelectConnectButton", FORM_W - 72 - 10, 11, "secondary", "compact", T("LOGIN_MODERN_CHANGE", uiScriptLocale.LOGIN_SELECT_BUTTON)),
			),
		},

		## Sign-in form
		{
			"name" : "LoginBoard", "type" : "window",
			"x" : CONTENT_X, "y" : CONTENT_TOP + 66, "width" : FORM_W, "height" : 264,
			"children" : (
				{"name" : "Heading", "type" : "text", "x" : 0, "y" : 0, "fontsize" : "LARGE", "text" : T("LOGIN_MODERN_TITLE", ""), "color" : COLOR_TEXT},
				{"name" : "SubHeading", "type" : "text", "x" : 0, "y" : 22, "text" : T("LOGIN_MODERN_SUBTITLE", ""), "color" : COLOR_MUTED},

				{"name" : "ID_Text", "type" : "text", "x" : 0, "y" : 50, "text" : uiScriptLocale.LOGIN_ID, "color" : COLOR_MUTED},
				InputBox("ID_Box", 68, (
					{
						"name" : "ID_EditLine", "type" : "editline", "x" : 10, "y" : 9, "width" : FORM_W - 20, "height" : 18,
						"input_limit" : ID_LIMIT_COUNT, "r" : 0.95, "g" : 0.93, "b" : 0.89, "a" : 1.0,
					},
				)),

				{"name" : "Password_Text", "type" : "text", "x" : 0, "y" : 110, "text" : uiScriptLocale.LOGIN_PASSWORD, "color" : COLOR_MUTED},
				InputBox("Password_Box", 128, (
					{
						"name" : "Password_EditLine", "type" : "editline", "x" : 10, "y" : 9, "width" : FORM_W - 90, "height" : 18,
						"input_limit" : PW_LIMIT_COUNT, "secret_flag" : 1, "r" : 0.95, "g" : 0.93, "b" : 0.89, "a" : 1.0,
					},
					Button("ShowPasswordButton", FORM_W - 72 - 4, 4, "secondary", "compact", T("LOGIN_MODERN_SHOW", "Show")),
				)),

				{
					"name" : "RememberWindow", "type" : "window", "x" : 0, "y" : 172, "width" : 220, "height" : 18,
					"children" : (
						{"name" : "RememberBox", "style" : ("not_pick",), "type" : "bar", "x" : 0, "y" : 2, "width" : 14, "height" : 14, "color" : COLOR_EDGE},
						{"name" : "RememberMark", "style" : ("not_pick",), "type" : "bar", "x" : 3, "y" : 5, "width" : 8, "height" : 8, "color" : COLOR_ACCENT},
						{"name" : "RememberText", "style" : ("not_pick",), "type" : "text", "x" : 22, "y" : 2, "text" : T("LOGIN_MODERN_REMEMBER", "Remember"), "color" : COLOR_TEXT},
					),
				},

				Button("LoginButton", 0, 204, "primary", "large", uiScriptLocale.LOGIN_CONNECT, {"x" : 0}),
				Button("LoginExitButton", FORM_W - 112, 204, "secondary", "large", uiScriptLocale.LOGIN_EXIT),
			),
		},

		## Server and channel picker
		{
			"name" : "ServerBoard", "type" : "bar",
			"x" : CONTENT_X, "y" : CONTENT_TOP, "width" : FORM_W, "height" : 330, "color" : COLOR_RAISED,
			"children" : (
				{"name" : "ServerAccent", "type" : "bar", "x" : 0, "y" : 0, "width" : FORM_W, "height" : 2, "color" : COLOR_ACCENT},
				{"name" : "Title", "type" : "text", "x" : 14, "y" : 12, "fontsize" : "LARGE", "text" : uiScriptLocale.LOGIN_SELECT_TITLE, "color" : COLOR_TEXT},
				{"name" : "ServersCaption", "type" : "text", "x" : 14, "y" : 40, "text" : T("LOGIN_MODERN_SERVERS", ""), "color" : COLOR_MUTED},
				{
					"name" : "ServerListBack", "type" : "bar", "x" : 10, "y" : 58, "width" : FORM_W - 20, "height" : 96, "color" : COLOR_INPUT,
					"children" : (
						{"name" : "ServerList", "type" : "listbox2", "x" : 4, "y" : 4, "width" : FORM_W - 28, "height" : 88, "row_count" : 5, "item_align" : 0},
					),
				},
				{"name" : "ChannelsCaption", "type" : "text", "x" : 14, "y" : 164, "text" : T("LOGIN_MODERN_CHANNELS", ""), "color" : COLOR_MUTED},
				{
					"name" : "ChannelListBack", "type" : "bar", "x" : 10, "y" : 182, "width" : FORM_W - 20, "height" : 96, "color" : COLOR_INPUT,
					"children" : (
						{"name" : "ChannelList", "type" : "listbox", "x" : 4, "y" : 4, "width" : FORM_W - 28, "height" : 88, "item_align" : 0},
					),
				},
				Button("ServerSelectButton", 10, 292, "primary", "large", uiScriptLocale.OK),
				Button("ServerExitButton", FORM_W - 112 - 10, 292, "secondary", "large", uiScriptLocale.LOGIN_SELECT_EXIT),
			),
		},
	),
}
