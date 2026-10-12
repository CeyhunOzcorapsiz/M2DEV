"""Single-press UI shortcuts and opt-in controller input; no packet replay."""
import json
import os
import tempfile

# Existing UI actions only. Gameplay/IME/modifier keys cannot be reassigned here.
ACTIONS = (("Envanter", 0x17), ("Harita", 0x32), ("Zindan rehberi", 0x43),
           ("Amblem", 0x16), ("Arts görünümü", 0x15), ("Loot özeti", 0x58))
KEYS = ((0x17,"I"),(0x32,"M"),(0x43,"F9"),(0x16,"U"),(0x15,"Y"),(0x58,"F12"),
        (0x25,"K"),(0x19,"P"))
DEFAULTS = {"version":1, "keys":[key for _, key in ACTIONS], "gamepad":False}

def Validate(value):
    if not isinstance(value,dict) or value.get("version") != 1:
        return False
    keys = value.get("keys")
    return (isinstance(keys,list) and len(keys)==len(ACTIONS) and
            all(type(key) is int and key in dict(KEYS) for key in keys) and
            len(set(keys))==len(keys) and type(value.get("gamepad")) is bool)

class Store:
    def __init__(self, path="controls.json"):
        self.path = path
        self.value = dict(DEFAULTS, keys=list(DEFAULTS["keys"]))
        self.revision = 0
        try:
            with open(path,"r",encoding="utf-8") as handle:
                text = handle.read(4097)
            if len(text)>4096:
                return
            value = json.loads(text)
            if Validate(value):
                self.value = value
        except (OSError, ValueError):
            pass

    def Save(self, value):
        if not Validate(value):
            return False
        temporary = None
        try:
            folder = os.path.dirname(os.path.abspath(self.path))
            with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=folder,
                                             prefix=".m2dev-controls-",delete=False) as handle:
                temporary = handle.name
                json.dump(value,handle,ensure_ascii=False)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary,self.path)
            temporary = None
            self.value = dict(value,keys=list(value["keys"]))
            self.revision += 1
            return True
        except OSError:
            return False
        finally:
            if temporary:
                try: os.unlink(temporary)
                except OSError: pass

def Assign(value, index, key, swap=False):
    """Collision is an explicit decision: reject first, swap only on confirmation."""
    if not Validate(value) or not 0<=index<len(ACTIONS) or key not in dict(KEYS):
        return False
    keys = list(value["keys"])
    if key in keys and keys.index(key)!=index:
        if not swap: return False
        other = keys.index(key)
        keys[other] = keys[index]
    keys[index] = key
    value["keys"] = keys
    return True

store = Store()

class Router:
    def __init__(self, press, release, keyHeld, settings=store):
        self.press, self.release, self.keyHeld = press, release, keyHeld
        self.settings = settings
        self.revision = settings.revision
        self.buttons = 0
        self.held = set()
        self.armed = False

    def Key(self, key):
        keys = self.settings.value["keys"]
        if key in keys:
            self.press("ui",keys.index(key))
            return True
        return key in DEFAULTS["keys"] # suppress a former binding, never double-dispatch

    def Reset(self):
        for action in self.held:
            if not self.keyHeld(action): self.release(action)
        self.held.clear()
        self.buttons = 0
        self.armed = False

    def Tick(self, state, allowed):
        if self.revision != self.settings.revision:
            self.Reset()
            self.revision = self.settings.revision
        if not allowed or not self.settings.value["gamepad"] or state is None:
            self.Reset()
            return
        buttons, lx, ly, rx, ry = state
        # Require neutral after enable, focus return, hotplug, or mapping change.
        if not self.armed:
            if not buttons and max(abs(lx),abs(ly),abs(rx),abs(ry))<8000:
                self.armed = True
            return
        desired = set()
        for action, active in (("up",ly>8000 or buttons&1), ("down",ly<-8000 or buttons&2),
                               ("left",lx<-8000 or buttons&4), ("right",lx>8000 or buttons&8),
                               ("attack",buttons&0x1000)):
            if active: desired.add(action)
        for action in self.held-desired:
            if not self.keyHeld(action): self.release(action)
        for action in desired:
            self.press(action) # existing engine held-state setter, not an attack packet
        self.held = desired
        edges = buttons & ~self.buttons
        for bit, kind, index in ((0x10,"ui",0),(0x20,"ui",1),(0x4000,"pickup",0),
                                 (0x100,"quick",0),(0x200,"quick",1),
                                 (0x2000,"quick",2),(0x8000,"quick",3)):
            if edges&bit: self.press(kind,index)
        self.buttons = buttons
