"""Read-only audit of committed UI packages, without checkout or GitHub access."""
import ast
import json
import subprocess
import sys

ROOT = "m2dev-client/assets/root/"
BRANCHES = (
    "intro-loading-screen", "overhaul-10-chat-tabs", "intro-select-screen",
    "intro-create-empire-screen", "ui-unified-appearance",
    "gfx-postprocess-atmosphere", "gfx-performance-crowd", "gfx-readability-camera",
    "content-discovery-starter", "char-tools-dps-profiles", "mob-info-journey-guide",
    "community-titles-lfg", "cosmetic-wardrobe-photo", "content-wiki-events",
    "content-portals-wave-defense",
)


def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8-sig")


def scan(branch):
    modern = ast.parse(git("show", branch + ":" + ROOT + "uimodern.py"))
    exports = {n.name for n in modern.body if isinstance(n, (ast.ClassDef, ast.FunctionDef))}
    exports.update(t.id for n in modern.body if isinstance(n, ast.Assign)
                   for t in n.targets if isinstance(t, ast.Name))
    findings = []
    checked = 0
    for path in git("diff", "--name-only", "--diff-filter=AM", "main", branch).splitlines():
        if not path.endswith(".py"):
            continue
        source = git("show", branch + ":" + path)
        checked += 1
        try:
            tree = ast.parse(source, filename=path)
        except SyntaxError as exc:
            findings.append({"path": path, "line": exc.lineno, "error": str(exc)})
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "uimodern":
                for name in node.names:
                    if name.name not in exports:
                        findings.append({"path": path, "line": node.lineno,
                                         "error": "Missing uimodern export: " + name.name})
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "ModernButton" and not node.args and not node.keywords):
                findings.append({"path": path, "line": node.lineno,
                                 "error": "ModernButton requires role and size; use CreateButton"})
    return {"branch": branch, "sha": git("rev-parse", branch).strip(),
            "python_files_checked": checked, "findings": findings}


if __name__ == "__main__":
    results = [scan("codex/" + name) for name in BRANCHES]
    print(json.dumps(results, ensure_ascii=False, indent=2))
    sys.exit(1 if any(r["findings"] for r in results) else 0)
