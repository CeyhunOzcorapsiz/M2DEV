"""Production Button/ToolTip long captions and a reproducible native TGA audit.

Native drawing is stubbed; measurements use Tahoma 12. This is not live FPS QA.
"""
import ast
import hashlib
import json
import struct
import sys
import types
from check_inventory_ui import NativeStub as InventoryStub, FONT, ASSETS, ROOT, load, nodes

class NativeStub(InventoryStub):
    # Native SetParent alone does not initialize Window.parentWindow.
    def SetParentProxy(self, parent):
        self.SetParent(parent)
        self.parentWindow = parent

    def GetParentProxy(self):
        return getattr(self, 'parentWindow', None)

tree = ast.parse((ASSETS / 'root/ui.py').read_text(encoding='utf-8'))
button_class = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Button')
methods = [n for n in button_class.body if isinstance(n, ast.FunctionDef) and n.name in (
    'SetUpVisual', 'SetText', 'SetFormToolTipText', 'SetToolTipText', 'SetToolTipWindow',
    'ShowToolTip', 'HideToolTip')]
for flag in (False, True):
    app = types.SimpleNamespace(ENABLE_MODERN_UI=flag, IsRTL=lambda: False)
    sys.modules['app'] = app
    ui = types.SimpleNamespace(**{name: NativeStub for name in (
        'Window', 'Button', 'Bar', 'TextLine', 'ThinBoard', 'Line')})
    sys.modules['ui'] = ui
    modern = load('uimodern', ASSETS / 'root/uimodern.py')
    screen = types.SimpleNamespace(GetScreenWidth=lambda: 800, GetScreenHeight=lambda: 600,
                                   GetMousePosition=lambda: (790, 590))
    tip_scope = {'ui': ui, 'uimodern': modern, 'wndMgr': screen,
                 'grp': types.SimpleNamespace(GenerateColor=lambda *args: 0xffffffff),
                 'localeInfo': types.SimpleNamespace(UI_DEF_FONT='Tahoma:12'),
                 'ToolTipBoard': modern.ModernPanel if flag else NativeStub}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'production-tooltip', 'exec'), tip_scope)
    sys.modules['uiToolTip'] = types.SimpleNamespace(ToolTip=tip_scope['ToolTip'])
    scope = {'TextLine': NativeStub, 'app': app,
             'wndMgr': types.SimpleNamespace(SetUpVisual=lambda *args: None),
             'createToolTipWindowDict': {'TEXT': NativeStub}}
    exec(compile(ast.Module(body=methods, type_ignores=[]), 'production-button', 'exec'), scope)
    Button = type('ProductionButton', (NativeStub,), {n.name: scope[n.name] for n in methods})
    for width in (38, 43, 53, 57, 60, 61, 72, 88, 96, 112, 160, 180):
        button = Button(); button.hWnd = 0; button.ButtonText = None; button.ToolTipText = None
        button.SetSize(width, 21)
        button.GetGlobalPosition = lambda: (600, 500)
        button.SetUpVisual(modern.ASSET_ROOT + 'system_38x19_secondary_default.tga')
        caption = 'Ödülü al / Güçlendirme açıklaması ' * 6
        button.SetText(caption)
        if flag:
            assert button._captionSource == caption
            assert FONT.getlength(button.ButtonText.text) <= width - 7
            assert ''.join(line.text for line in button.ToolTipText.childrenList).replace(' ', '') == caption.replace(' ', '')
            button.ShowToolTip()
            x, y = button.ToolTipText.position
            assert 0 <= x + 600 <= 800 - button.ToolTipText.GetWidth(), (flag, width, x, y, button.ToolTipText.GetWidth(), button.ToolTipText.GetParentProxy())
            assert 0 <= y + 500 <= 600 - button.ToolTipText.GetHeight()
            button.SetText('A'); assert button.ToolTipText is None
        else:
            assert button.ButtonText.text == caption and button.ToolTipText is None
        button.SetToolTipText('Eşya adı\nTam açıklama')
        tip = button.ToolTipText
        button.SetText('Sonraki çok uzun işlem adı ' * 5)
        assert button.ToolTipText is tip  # Caption updates must not replace explicit explanations.
        if flag:
            assert [line.text for line in tip.childrenList] == ['Eşya adı', 'Tam açıklama']
            button.ShowToolTip(); button.HideToolTip()
            replacement = NativeStub()
            button.SetToolTipWindow(replacement)
            button.SetText(caption); assert button.ToolTipText is replacement
            hidden = []
            replacement.Hide = lambda: hidden.append(True)
            button.SetToolTipText('Yeni açıklama')
            assert hidden == [True] and button.ToolTipText is not replacement
        label = NativeStub(); modern.SetBoundedLabel(label, caption, 128)
        assert label._fullText == caption
        assert (FONT.getlength(label.text) <= 129) if flag else label.text == caption

asset_dir = ASSETS / 'ETC/ymir work/ui/modern'
records = []
for path in sorted(asset_dir.glob('*.tga')):
    if path.name == 'rokin2_logo.tga':
        continue
    data = path.read_bytes()
    width, height = struct.unpack_from('<HH', data, 12)
    assert data[:3] == bytes((0, 0, 2)) and data[16] == 32 and data[17] in (0x08, 0x28), path
    assert width > 0 and height > 0 and len(data) in (18 + width * height * 4, 18 + width * height * 4 + 26), path
    records.append({'file': path.name, 'width': width, 'height': height, 'bytes': len(data),
                    'sha256': hashlib.sha256(data).hexdigest()})
mapping = load('uimodernsystemdata', ASSETS / 'root/uimodernsystemdata.py').BUTTON_IMAGES
for width, height, state in mapping.values():
    for role in ('primary', 'secondary', 'danger'):
        image = asset_dir / f'system_{width}x{height}_{role}_{state}.tga'
        assert image.is_file(), image
report = {'format': 'uncompressed TGA / BGRA32 / top-left alpha', 'files': records,
          'file_count': len(records), 'disk_bytes': sum(r['bytes'] for r in records),
          'base_level_rgba_bytes': sum(r['width'] * r['height'] * 4 for r in records),
          'memory_note': 'Sum of all base levels only; not measured residency, mipmaps, driver overhead or FPS.'}
target = ROOT / 'docs/design/ui06-asset-audit.json'
encoded = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
if '--write-report' in sys.argv:
    target.write_text(encoded, encoding='utf-8')
else:
    assert target.read_text(encoding='utf-8') == encoded, 'Asset report stale; run --write-report'
print(f'Production captions/tooltips passed in both modes; {len(records)} TGAs validated, {report["disk_bytes"]} bytes.')
