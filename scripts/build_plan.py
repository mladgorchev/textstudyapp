"""Step 3: order every card for study and work out when each page becomes readable.

Learning order (= the order Anki introduces new cards):
  1. Grammar      — particles & function words (hand-written notes, scripts/grammar.py)
  2. Foundation   — the 300 most frequent content words of the whole book
  3. Reading      — every other word that occurs 2+ times, in order of first appearance
  4. Rare         — words that occur only once (suspended in Anki; glossed in the reader)

Output: data/plan.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from grammar import GRAMMAR  # noqa: E402
from sections import SECTIONS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FOUNDATION_SIZE = 300


def main():
    vocab = json.loads((DATA / "vocab.json").read_text())
    by_tib = {v["tib"]: v for v in vocab}

    grammar_keys = set()
    grammar_cards = []
    for key, variants, name, expl, ex in GRAMMAR:
        forms = variants.split()
        grammar_keys.update(forms)
        grammar_keys.add(key)
        freq = sum(by_tib[f]["freq"] for f in set(forms) | {key} if f in by_tib)
        grammar_cards.append({"kind": "grammar", "tib": " ".join(forms), "key": key,
                              "name": name, "expl": expl, "ex": ex, "freq": freq})
    NOT_WORDS = {"ལ་མ་", "པར་"}   # segmentation artefacts (particle + particle)
    for v in vocab:
        if v["tib"] in grammar_keys or v["tib"] in NOT_WORDS:
            v["particle"] = True
        if v["tib"] in NOT_WORDS:
            v["gloss"] = "two particles run together (" + " + ".join(v["tib"].rstrip("་").split("་")) + ") — see Grammar"

    content = [v for v in vocab if not v["particle"] and v["gloss"]]
    foundation = sorted(content, key=lambda v: -v["freq"])[:FOUNDATION_SIZE]
    fids = {v["id"] for v in foundation}
    reading = sorted((v for v in content if v["id"] not in fids and v["freq"] >= 2),
                     key=lambda v: (v["first"], v["id"]))
    rare = sorted((v for v in content if v["id"] not in fids and v["freq"] == 1),
                  key=lambda v: (v["first"], v["id"]))

    order = []
    for g in grammar_cards:
        order.append({**g, "stage": "grammar"})
    for stage, lst in (("foundation", foundation), ("reading", reading), ("rare", rare)):
        for v in lst:
            order.append({"kind": "word", "id": v["id"], "stage": stage})
    for i, c in enumerate(order, 1):
        c["pos"] = i

    # page p is "ready" once every non-rare word first seen on pages <= p is introduced
    pos_of = {c["id"]: c["pos"] for c in order if c["kind"] == "word" and c["stage"] != "rare"}
    learnable = len(grammar_cards) + len(foundation) + len(reading)
    pages = sorted({v["first"] for v in vocab})
    last_page = max(pages)
    ready, run = {}, len(grammar_cards) + len(foundation)
    first_by_page = {}
    for v in vocab:
        if v["id"] in pos_of:
            first_by_page.setdefault(v["first"], []).append(pos_of[v["id"]])
    for p in range(1, last_page + 1):
        run = max([run] + first_by_page.get(p, []))
        ready[p] = run

    plan = {
        "counts": {"grammar": len(grammar_cards), "foundation": len(foundation),
                   "reading": len(reading), "rare": len(rare), "learnable": learnable},
        "order": order,
        "page_ready": ready,
        "sections": [{"level": s[0], "start": s[1], "tib": s[2], "en": s[3]} for s in SECTIONS],
        "last_page": last_page,
    }
    (DATA / "plan.json").write_text(json.dumps(plan, ensure_ascii=False))
    (DATA / "vocab.json").write_text(json.dumps(vocab, ensure_ascii=False))
    print(json.dumps(plan["counts"]), file=sys.stderr)


if __name__ == "__main__":
    main()
