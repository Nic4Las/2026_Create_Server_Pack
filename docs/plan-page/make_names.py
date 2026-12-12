"""Writes names.json: English names of every item id the plan page shows."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parents[2]
plan = json.loads((root / "tools/quests/out/plan.json").read_text(encoding="utf-8"))
reg = {}
for line in (root / "docs/registry/items.tsv").read_text(encoding="utf-8").splitlines():
    parts = line.split("\t")
    if len(parts) == 2 and "." not in parts[1].split(" ")[0]:
        reg[parts[0]] = parts[1]
ids = set()
for q in plan["quests"]:
    for t in q["tasks"]:
        if t.get("item"):
            ids.add(t["item"])
for a in plan["ages"]:
    for d in (a.get("donations") or {}).values():
        ids.add(d["item"])
out = {i: reg[i] for i in sorted(ids) if i in reg}
(pathlib.Path(__file__).parent / "names.json").write_text(json.dumps(out, indent=0), encoding="utf-8")
print(len(out), "names")
