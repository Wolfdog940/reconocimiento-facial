import ast
from graphlib import TopologicalSorter
from pathlib import Path
from sys import stdlib_module_names


def test_dependency_direction():
    allowed = {
        "domain": set(),
        "application": {"domain"},
        "infrastructure": {"domain", "application"},
        "presentation": {"application", "domain"},
        "bootstrap": {"presentation", "application", "infrastructure", "domain"},
    }
    graph = TopologicalSorter()
    paths = list(Path("src/app").rglob("*.py"))
    assert set(allowed) <= {p.parts[2] for p in paths if len(p.parts) > 3}
    for path in paths:
        if len(path.parts) < 4:
            continue
        layer = path.parts[2]
        for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(n, ast.ImportFrom):
                assert n.level == 0
                mods = [n.module or ""]
            elif isinstance(n, ast.Import):
                mods = [a.name for a in n.names]
            else:
                continue
            for mod in mods:
                top, *rest = mod.split(".")
                if top == "app":
                    assert rest and (rest[0] == layer or rest[0] in allowed[layer]), (path, mod)
                    graph.add(".".join(path.with_suffix("").parts[1:]), mod)
                elif layer in {"domain", "application"}:
                    assert top in stdlib_module_names, (path, mod)
    tuple(graph.static_order())
