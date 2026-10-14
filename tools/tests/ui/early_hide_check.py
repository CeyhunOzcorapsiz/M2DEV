"""ui.Window.__init__ calls self.Hide() before a subclass __init__ has set anything. A Hide/Show/
Close override that reads an instance attribute assigned only later in __init__ (and not on the
class) raises AttributeError while the window is being created, e.g. the inventory window made the
game phase fail and left the client on the loading screen.
"""
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "m2dev-client" / "assets" / "root"
HOOKS = ("Hide", "Show", "OnHide", "Close")


def self_reads(func):
    names = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self" \
                and isinstance(node.ctx, ast.Load):
            names.add(node.attr)
    # getattr(self, "x", ...) / hasattr(self, "x") are guarded reads.
    guarded = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("getattr", "hasattr") \
                and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
            guarded.add(node.args[1].value)
    return names - guarded


def main():
    problems = []
    for path in sorted(ROOT.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
            init = methods.get("__init__")
            if not init:
                continue
            class_attrs = {t.id for n in cls.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
            class_attrs |= set(methods)
            # Only attributes assigned after the base-class __init__ call are unset when Hide() runs.
            base_call = next((i for i, st in enumerate(init.body) if isinstance(st, ast.Expr)
                              and isinstance(st.value, ast.Call) and isinstance(st.value.func, ast.Attribute)
                              and st.value.func.attr == "__init__"), None)
            if base_call is None:
                continue
            assigned_in_init = {t.attr for st in init.body[base_call + 1:] for n in ast.walk(st)
                                if isinstance(n, (ast.Assign, ast.AnnAssign))
                                for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
                                if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"}
            assigned_before = {t.attr for st in init.body[:base_call] for n in ast.walk(st)
                               if isinstance(n, ast.Assign) for t in n.targets
                               if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"}
            assigned_in_init -= assigned_before
            hide = methods.get("Hide")
            if not hide:
                continue
            # Methods reached from Hide inside the same class are checked too.
            reads, todo, seen = set(), [hide], set()
            while todo:
                func = todo.pop()
                if func.name in seen:
                    continue
                seen.add(func.name)
                for name in self_reads(func):
                    if name in methods and name not in seen:
                        todo.append(methods[name])
                    reads.add(name)
            risky = sorted(n for n in reads if n in assigned_in_init and n not in class_attrs)
            if risky:
                problems.append("%s:%s.Hide reads %s before __init__ sets them" % (path.name, cls.name, ", ".join(risky)))
    if problems:
        print("\n".join(problems))
        return 1
    print("early Hide(): no window reads an attribute that only __init__ sets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
