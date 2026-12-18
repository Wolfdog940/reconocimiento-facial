import json
from pathlib import Path

report = json.loads(Path("coverage.json").read_text())["files"]
for layer, limit in dict(domain=95, application=90, infrastructure=85, presentation=90).items():
    rows = [v["summary"] for k, v in report.items() if layer in Path(k).parts]
    percent = (
        100
        * sum(r["covered_lines"] + r["covered_branches"] for r in rows)
        / sum(r["num_statements"] + r["num_branches"] for r in rows)
    )
    print(layer, round(percent, 2))
    if percent < limit:
        raise SystemExit(f"Cobertura insuficiente en {layer}")
