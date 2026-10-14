"""Static check of the modern login layout: required loader keys, names bound by intrologin.py,
no duplicate names and nothing off-screen at common resolutions."""
import os
import re
import sys
import types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SCRIPT = os.path.join(ROOT, "m2dev-client", "assets", "uiscript", "uiscript", "loginwindow.py")
INTRO = os.path.join(ROOT, "m2dev-client", "assets", "root", "intrologin.py")
# Mirrors the *_KEY_LIST tuples of ui.PythonScriptLoader.
KEYS = {"bar": ("width", "height"), "line": ("width", "height"), "window": ("width", "height"),
        "editline": ("width", "height", "input_limit"), "listbox": ("width", "height"),
        "listbox2": ("width", "height"), "expanded_image": ("image",), "text": (), "button": ()}

def main():
    loc = types.ModuleType("uiScriptLocale")
    for key in ("LOGIN_DEFAULT_SERVERADDR", "LOGIN_SELECT_BUTTON", "LOGIN_ID", "LOGIN_PASSWORD", "LOGIN_CONNECT",
                "LOGIN_EXIT", "LOGIN_SELECT_TITLE", "OK", "LOGIN_SELECT_EXIT"):
        setattr(loc, key, key)
    sys.modules["uiScriptLocale"] = loc
    with open(INTRO, encoding="utf-8") as f:
        needed = set(re.findall(r'GetObject\("(\w+)"\)', f.read())) | {"Title"}
    failures = []
    for width, height in ((800, 600), (1024, 768), (1920, 1080)):
        env = {"SCREEN_WIDTH": width, "SCREEN_HEIGHT": height}
        with open(SCRIPT, "rb") as f:
            exec(compile(f.read(), SCRIPT, "exec"), env)
        seen = set()

        def visit(node, ox, oy, path):
            kind = node.get("type", "window")
            for key in ("x", "y") + KEYS.get(kind, ()):
                if key not in node:
                    failures.append("missing %s in %s" % (key, path))
            x, y = ox + int(node.get("x", 0)), oy + int(node.get("y", 0))
            w, h = int(node.get("width", 0)), int(node.get("height", 0))
            if kind != "expanded_image" and (x < 0 or y < 0 or x + w > width or y + h > height):
                failures.append("%dx%d: %s off-screen at %d,%d %dx%d" % (width, height, path, x, y, w, h))
            name = node.get("name")
            if name in seen:
                failures.append("duplicate name " + name)
            seen.add(name)
            for child in node.get("children", ()):
                visit(child, x, y, path + "/" + child.get("name", "?"))

        visit(env["window"], 0, 0, "LoginWindow")
        missing = needed - seen
        if missing:
            failures.append("names used by intrologin.py but absent: %s" % sorted(missing))
    if failures:
        print("\n".join(failures))
        return 1
    print("login layout: keys, %d bound names, nothing off-screen at 800x600, 1024x768, 1920x1080" % len(needed))
    return 0

if __name__ == "__main__":
    sys.exit(main())
