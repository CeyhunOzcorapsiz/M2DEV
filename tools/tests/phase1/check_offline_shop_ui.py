"""Exercise real market UI methods with fake net/interface objects, without launching the game."""

import ast
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[3]


def load_methods(relative, class_name, methods, namespace):
    tree = ast.parse((ROOT / relative).read_text(encoding="utf-8-sig"))
    original = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name)
    selected = [node for node in original.body if isinstance(node, ast.FunctionDef) and node.name in methods]
    if {node.name for node in selected} != set(methods):
        raise RuntimeError(f"UI method missing in {relative}")
    cls = ast.ClassDef(name=class_name, bases=[], keywords=[], body=selected, decorator_list=[])
    module = ast.fix_missing_locations(ast.Module(body=[cls], type_ignores=[]))
    exec(compile(module, relative, "exec"), namespace)
    return namespace[class_name]()


def main():
    requests = []
    messages = []
    chat = SimpleNamespace(CHAT_TYPE_INFO=1, AppendChat=lambda *args: messages.append(args))
    namespace = {"net": SimpleNamespace(SendOfflineShopSearch=requests.append)}
    tree = ast.parse((ROOT / "m2dev-client/assets/root/uiofflineshop.py").read_text(encoding="utf-8-sig"))
    class_name = next(node.name for node in tree.body if isinstance(node, ast.ClassDef)
                      and any(isinstance(method, ast.FunctionDef) and method.name == "__OnSearchClick"
                              for method in node.body))
    ui = load_methods("m2dev-client/assets/root/uiofflineshop.py", class_name,
                      ["__OnSearchClick", "__OnRefreshClick"], namespace)
    ui.searchEdit = SimpleNamespace(GetText=lambda: "  11299  ")
    getattr(ui, f"_{class_name}__OnSearchClick")()
    ui.searchEdit = SimpleNamespace(GetText=lambda: "  Pazar adı  ")
    getattr(ui, f"_{class_name}__OnSearchClick")()
    getattr(ui, f"_{class_name}__OnRefreshClick")()
    assert requests == ["11299", "Pazar adı", ""]
    # Flag-off client: the native binding is absent and UI handlers remain safe.
    namespace["net"] = SimpleNamespace()
    getattr(ui, f"_{class_name}__OnSearchClick")()
    getattr(ui, f"_{class_name}__OnRefreshClick")()
    assert len(requests) == 3

    events = []
    game = load_methods("m2dev-client/assets/root/game.py", "GameWindow",
                        ["BINARY_OfflineShopSearch", "__OfflineShop_ClearSearch", "__OfflineShop_SearchResult"],
                        {"chat": chat})
    game.interface = SimpleNamespace(OnOfflineShopClearSearch=lambda: events.append("clear"),
                                     OnOfflineShopSearchResult=lambda *args: events.append(args))
    row = (1, 2, "owner", "shop title", 11299, 1, 2000000000)
    game.BINARY_OfflineShopSearch(0, [row])
    assert events == ["clear", row]
    game.BINARY_OfflineShopSearch(1, [])
    assert events == ["clear", row] and len(messages) == 1
    game.BINARY_OfflineShopSearch(0, [])
    assert events[-1] == "clear"
    info_requests = []
    info_namespace = {"net": SimpleNamespace(SendOfflineShopInfo=lambda:info_requests.append(True))}
    own_ui = load_methods("m2dev-client/assets/root/uiofflineshop.py",class_name,["__RequestMyInfo"],info_namespace)
    getattr(own_ui,f"_{class_name}__RequestMyInfo")()
    info_namespace["net"] = SimpleNamespace()
    getattr(own_ui,f"_{class_name}__RequestMyInfo")()
    assert info_requests == [True]
    info_events = []
    own = load_methods("m2dev-client/assets/root/game.py","GameWindow",
        ["BINARY_OfflineShopInfo","__OfflineShop_MyInfo","__OfflineShop_MyItem"],{"chat":chat})
    own.interface = SimpleNamespace(OnOfflineShopMyInfo=lambda *args:info_events.append(args),
                                   OnOfflineShopMyItem=lambda *args:info_events.append(args))
    own.BINARY_OfflineShopInfo(0,1,2**40,2**32,"Pazar_Özgün Ad",[(1,11299,2,2000000000)])
    assert info_events == [(1,2**40,2**32,"Pazar_Özgün Ad"),(1,11299,2,2000000000)]
    own.BINARY_OfflineShopInfo(1,0,0,0,"",[])
    assert len(info_events)==2 and len(messages)==2
    own.BINARY_OfflineShopInfo(0,0,999,0,"",[])
    assert info_events[-1]==(0,999,0,"")
    print("Offline shop typed UI/Unicode/flag-off/error regressions passed")


if __name__ == "__main__":
    main()
