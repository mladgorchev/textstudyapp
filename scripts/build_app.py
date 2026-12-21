"""Step 5: bake all data into one self-contained HTML file: docs/index.html (the GitHub Pages site)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from focus import FOCUS  # noqa: E402
from sections import SECTIONS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
assert len(FOCUS) == len(SECTIONS), (len(FOCUS), len(SECTIONS))


def main():
    vocab = json.loads((DATA / "vocab.json").read_text())
    plan = json.loads((DATA / "plan.json").read_text())
    reader = json.loads((DATA / "reader.json").read_text())
    stats = json.loads((DATA / "stats.json").read_text())
    V = [None] * (max(v["id"] for v in vocab) + 1)
    for v in vocab:
        V[v["id"]] = [v["tib"], v["wylie"], v["gloss"], v["freq"], v["first"], 1 if v["particle"] else 0]
    grammar, order = [], []
    for c in plan["order"]:
        if c["kind"] == "grammar":
            order.append({"k": "g", "gi": len(grammar), "s": "grammar"})
            grammar.append({k: c[k] for k in ("tib", "name", "expl", "ex", "freq")})
        else:
            order.append({"k": "w", "id": c["id"], "s": c["stage"]})
    data = {
        "vocab": V, "order": order, "grammar": grammar, "counts": plan["counts"],
        "page_ready": {int(k): v for k, v in plan["page_ready"].items()},
        "sections": plan["sections"], "focus": FOCUS, "last_page": plan["last_page"],
        "reader": {r["page"]: r["toks"] for r in reader}, "stats": stats,
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (ROOT / "app" / "template.html").read_text().replace("/*DATA*/", blob)
    out = ROOT / "docs" / "index.html"
    out.write_text(html)
    print(f"{out} ({len(html.encode()) // 1024} KB)", file=sys.stderr)


if __name__ == "__main__":
    main()
