"""Real shared dialogs/TextLine: long words, paging, callbacks, resize and legacy."""
import ast
import re
import sys
import types
import check_system_ui as system

tree = ast.parse((system.ASSETS / 'root/ui.py').read_text(encoding='utf-8'))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'TextLine')
method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'SetText')
handles = {}
scope = {'wndMgr': types.SimpleNamespace(SetText=lambda handle, text: setattr(handles[handle], 'text', text))}
exec(compile(ast.Module(body=[method], type_ignores=[]), 'actual-text-line', 'exec'), scope)
class TextLine(system.NativeStub):
    def __init__(self, *args):
        super().__init__(*args)
        self.hWnd = id(self); handles[self.hWnd] = self
        self.fontName = 'Tahoma:12'
        self.textHAlign, self.textVAlign = 'center', 'center'
        self.extraLines = []
    SetText = scope['SetText']
scope['TextLine'] = TextLine
system.ui.TextLine = TextLine
modern = system.modern
# Literal path/URL segments must not become paragraph separators.
for source in ('docs/new', 'https://example.test/news', 'pay/n', r'first\nsecond'):
    expected = source.replace("\\n", "\n").split("\n")
    assert modern.WrapDialogMessage(source, 1000) == expected
    label = TextLine(); label.SetText(source)
    assert [label.text] + [line.text for line in label.extraLines] == expected

for flag in (False, True):
    modern.ENABLED = flag
    system.app.ENABLE_MODERN_UI = flag
    for width, height in ((1024,768), (1280,720), (1920,1080), (800,600)):
        sys.modules['wndMgr'] = types.SimpleNamespace(GetScreenWidth=lambda:width, GetScreenHeight=lambda:height)
        for kind in ('PopupDialog', 'QuestionDialog'):
            dialog = system.commonScope[kind]()
            events = []
            dialog.SetAcceptEvent(lambda:events.append('accept'))
            if kind == 'QuestionDialog': dialog.SetCancelEvent(lambda:events.append('cancel'))
            text = ('UzunTürkçeTekKelime' * 16 + ' açıklama ve maliyet\n\n') * 5
            dialog.SetText(text)
            if not flag:
                assert not hasattr(dialog, '_modernMessage')
                label = dialog.message if kind == 'PopupDialog' else dialog.textLine
                assert label.text == text
                continue
            message = dialog._modernMessage
            assert message.source == text and len(message.pages) > 1
            all_lines = [line for page in message.pages for line in page]
            assert re.sub(r'\s', '', ''.join(all_lines)) == re.sub(r'\s', '', text)
            assert all(system.FONT.getlength(line) <= message.width - 39 for line in all_lines)
            while message.page + 1 < len(message.pages):
                displayed = [message.label.text] + [line.text for line in message.label.extraLines]
                assert displayed == message.pages[message.page]
                assert message.label.position[1] + len(displayed)*20 <= message.previous.position[1] + 2
                assert dialog.GetHeight() <= height - 40
                assert all(button.position[1]+button.GetHeight() <= dialog.GetHeight() for button in message.buttons)
                message.next.event()
            assert not message.next.enabled
            message.Turn(10); assert message.page == len(message.pages)-1
            message.previous.event(); assert message.page == len(message.pages)-2
            message.Turn(-10000); assert message.page == 0 and not message.previous.enabled
            assert events == []  # Navigation never triggers accept/cancel.
            dialog.SetWidth(400)
            assert message.source == text and message.width == 400
            dialog.SetWidth(180)
            assert message.width == 240
            assert message.previous.position[0] + message.previous.GetWidth() < message.next.position[0]
            dialog.SetText('Kısa mesaj')
            assert message.pages == [['Kısa mesaj']] and message.label.extraLines == []
            assert not message.previous.IsShow() and not message.next.IsShow() and dialog.GetHeight()==105
            if kind == 'PopupDialog':
                dialog.OnIMEReturn(); assert events == ['accept']
            else:
                dialog.acceptButton.event(); dialog.cancelButton.event()
                assert events == ['accept','cancel']
                dialog.OnPressEscapeKey(); assert not dialog.IsShow()
print('Real popup/question messages: native multiline, paging, resize, action isolation and legacy at four resolutions passed.')
