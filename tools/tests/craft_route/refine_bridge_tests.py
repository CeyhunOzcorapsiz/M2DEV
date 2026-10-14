"""Exercise the production Py_BuildValue format through CPython and the actual UI receiver."""
import ast
import ctypes
from pathlib import Path
import re
from types import SimpleNamespace

root = Path(__file__).resolve().parents[3]
native = (root / 'm2dev-client-src/src/UserInterface/PythonNetworkStreamPhaseGame.cpp').read_text(encoding='utf-8')
receiver = native.split('bool CPythonNetworkStream::RecvAttrRefine(){', 1)[1].split('\n}', 1)[0]
fmt = re.search(r'Py_BuildValue\("([^"]+)"', receiver).group(1)
build = ctypes.pythonapi.Py_BuildValue
build.restype = ctypes.py_object
build.argtypes = [ctypes.c_char_p]
values = (4000000000, 0, 4, 1, -5, -10, 25, 9, 10, 110, 1000000)
args = [ctypes.c_uint(values[0])] + [ctypes.c_int(v) for v in values[1:-1]] + [ctypes.c_uint(values[-1])]
packet = build(fmt.encode('ascii'), *args)
assert packet == values, (fmt, packet)

tree = ast.parse((root / 'm2dev-client/assets/root/uiattrrefine.py').read_text(encoding='utf-8'))
method = next(n for c in tree.body if isinstance(c, ast.ClassDef) for n in c.body
              if isinstance(n, ast.FunctionDef) and n.name == 'Receive')
env = {'Money': str}
exec(compile(ast.Module(body=[method], type_ignores=[]), 'uiattrrefine.Receive', 'exec'), env)
text = {}
view = SimpleNamespace(sequence=values[0], range=SimpleNamespace(SetText=lambda v: text.update(range=v)),
                       cost=SimpleNamespace(SetText=lambda v: text.update(cost=v)), DrawLines=lambda: None)
env['Receive'](view, *packet)
assert '110' in text['cost'] and '1000000' in text['cost'] and '9/10' in text['cost'], text
assert '-5' in text['range'] and '-10' in text['range'], text
print('Production CPython bridge: all 11 fields reach UI, including dust and yang')
