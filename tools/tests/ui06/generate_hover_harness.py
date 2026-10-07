"""Exercise production hover/click guards, replacing only native/Python adapters."""
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[3]
source = (root / 'm2dev-client-src/src/EterPythonLib/PythonWindow.cpp').read_text(encoding='utf-8')
methods = []
for name, result in (('OnMouseOverIn', 'void'), ('OnMouseOverOut', 'void'),
                     ('OnMouseLeftButtonDown', 'BOOL'), ('OnMouseLeftButtonUp', 'BOOL')):
    start = source.index(result + ' CButton::' + name + '()')
    end = source.index('{', start) + 1
    depth = 1
    while depth:
        depth += (source[end] == '{') - (source[end] == '}')
        end += 1
    methods.append(source[start:end])
Path(sys.argv[1]).write_text('''#include <cstdlib>
#include <string>
#include <vector>
using BOOL = bool;
#define TRUE true
#define FALSE false
std::vector<std::string> callbacks;
int BuildEmptyTuple() { return 0; }
void PyCallClassMemberFunc(int, const char* name, int) { callbacks.emplace_back(name); }
class CButton { public:
bool enabled = true, m_isPressed = false;
int m_poHandler = 0, over = 0, up = 0, down = 0, reset = 0;
bool IsEnable() { return enabled; }
bool IsPressed() { return m_isPressed; }
void Over() { ++over; }
void SetUp() { ++reset; }
void Down() { ++down; }
void Up() { ++up; }
void OnMouseOverIn(); void OnMouseOverOut();
BOOL OnMouseLeftButtonDown(); BOOL OnMouseLeftButtonUp();
};
''' + '\n'.join(methods) + '''
void check(bool value) { if (!value) std::abort(); }
int main() {
    CButton button;
    button.OnMouseOverIn(); button.OnMouseOverOut();
    check(button.over == 1 && button.reset == 1);
    check(callbacks == std::vector<std::string>({"ShowToolTip", "HideToolTip"}));
    button.OnMouseLeftButtonDown(); button.OnMouseLeftButtonUp();
    check(button.down == 1 && button.up == 1 && !button.m_isPressed);
    callbacks.clear(); button.enabled = false;
    button.OnMouseOverIn(); button.OnMouseOverOut();
#ifdef ENABLE_MODERN_UI
    check(callbacks == std::vector<std::string>({"ShowToolTip", "HideToolTip"}));
#else
    check(callbacks.empty());
#endif
    check(button.over == 1 && button.reset == 1);
    button.OnMouseLeftButtonDown(); button.OnMouseLeftButtonUp();
    check(button.down == 1 && button.up == 1 && !button.m_isPressed);
}
''', encoding='utf-8')
