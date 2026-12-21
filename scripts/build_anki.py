"""Step 4: write the Anki deck  ->  docs/Kunzang_Lamai_Shelung_vocab.apkg

New cards are positioned in learning order (see build_plan.py), so with
"New cards/day" set in Anki you follow the reading plan automatically.
Words that occur only once are included but suspended (tag freq::once).
Re-importing an updated deck keeps your review history (stable note GUIDs).
"""
import html
import json
import re
import sys
from pathlib import Path

import genanki

sys.path.insert(0, str(Path(__file__).parent))
from sections import SECTIONS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "docs" / "Kunzang_Lamai_Shelung_vocab.apkg"

MODEL_ID = 1735600001
DECK_ID = 1735600002

CSS = """@import url("https://fonts.googleapis.com/css2?family=Noto+Serif+Tibetan&display=swap");
.card { font-family: -apple-system, "Segoe UI", Roboto, sans-serif; font-size: 18px;
        text-align: center; color: #222; background: #fbf8f1; line-height: 1.5; }
.nightMode .card, .night_mode .card { color: #eee; background: #1e1e1e; }
.tib { font-family: "Noto Serif Tibetan", "Jomolhari", "Monlam Uni OuChan2", "Microsoft Himalaya", "Kailasa", serif;
       font-size: 54px; line-height: 1.6; }
.tib.small { font-size: 26px; }
.wylie { color: #8a6d3b; font-style: italic; margin-top: 4px; }
.gloss { font-size: 22px; margin: 14px auto; max-width: 640px; }
.ex { font-family: "Noto Serif Tibetan", "Jomolhari", "Microsoft Himalaya", "Kailasa", serif;
      font-size: 28px; margin: 16px auto; max-width: 680px; text-align: left; }
.ex b { color: #b03a2e; }
.meta { font-size: 13px; color: #888; }
details { text-align: left; max-width: 680px; margin: 10px auto; font-size: 14px; }
details p { margin: 6px 0; }
.stage { display:inline-block; font-size: 12px; padding: 1px 8px; border-radius: 9px; background:#e8dcc2; color:#5a4720; }
"""

FRONT = """<div class="stage">{{Stage}}</div>
<div class="tib">{{Tibetan}}</div>
{{#Hint}}<div class="meta">{{Hint}}</div>{{/Hint}}"""

BACK = """{{FrontSide}}<hr id="answer">
<div class="wylie">{{Wylie}}</div>
<div class="gloss">{{Gloss}}</div>
{{#Example}}<div class="ex">{{Example}}</div>{{/Example}}
<div class="meta">{{Source}}</div>
{{#More}}<details><summary>More dictionary entries</summary>{{More}}</details>{{/More}}"""

MODEL = genanki.Model(
    MODEL_ID, "Kunzang Lamé Shelung word",
    fields=[{"name": n} for n in ["Key", "Tibetan", "Wylie", "Gloss", "Example", "Source",
                                    "More", "Stage", "Hint", "Frequency"]],
    templates=[{"name": "Tibetan → English", "qfmt": FRONT, "afmt": BACK}],
    css=CSS,
)

DICT_NAMES = {"RY": "Rangjung Yeshe", "IW": "Ives Waldo", "84k": "84000", "Hop": "Hopkins",
              "JV": "Jim Valby", "Ber": "Berzin", "Verb": "Verbinator", "checked": "Hand-checked gloss"}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]


def section_tag(idx):
    lvl, start, tib, en = SECTIONS[idx]
    # tag by top-level chapter: find the nearest level<=1 section at or before idx
    for j in range(idx, -1, -1):
        if SECTIONS[j][0] <= 1:
            num = f"{SECTIONS[j][1]:03d}"
            return f"KZ::p{num}-{slug(SECTIONS[j][3])}"
    return "KZ::other"


def freq_tag(rank, freq):
    if freq == 1:
        return "freq::once"
    for n in (100, 300, 500, 1000, 2000):
        if rank <= n:
            return f"freq::top{n}"
    return "freq::rest"


class Note(genanki.Note):
    @property
    def guid(self):
        return genanki.guid_for("kzlz", self.fields[0])


def main():
    vocab = {v["id"]: v for v in json.loads((DATA / "vocab.json").read_text())}
    plan = json.loads((DATA / "plan.json").read_text())
    rank = {v["id"]: i for i, v in enumerate(sorted(vocab.values(), key=lambda v: -v["freq"]), 1)}

    deck = genanki.Deck(DECK_ID, "ཀུན་བཟང་བླ་མའི་ཞལ་ལུང་ · Words of My Perfect Teacher")
    for c in plan["order"]:
        if c["kind"] == "grammar":
            note = Note(
                model=MODEL, due=c["pos"],
                fields=[f"grammar:{c['key']}", c["tib"].replace(" ", " · "), "",
                        f"<b>{html.escape(c['name'])}</b><br><span style='font-size:17px'>{html.escape(c['expl'])}</span>",
                        html.escape(c["ex"]), f"Grammar · appears ≈{c['freq']}× in the text",
                        "", "Grammar", "particle / function word", str(c["freq"])],
                tags=["KZ::00-grammar", "stage::1-grammar"],
            )
            note.fields[1] = f"<span class='tib small' style='font-size:40px'>{note.fields[1]}</span>"
            deck.add_note(note)
            continue
        v = vocab[c["id"]]
        ex = html.escape(v["ex"])
        if ex and v["tib"].rstrip("་") in ex:
            ex = ex.replace(v["tib"].rstrip("་"), f"<b>{v['tib'].rstrip('་')}</b>", 1)
        sec = SECTIONS[v["sec"]]
        src = (f"{DICT_NAMES.get(v['src'], v['src'])} · {v['freq']}× in the text · "
               f"first on p. {v['first']} ({html.escape(sec[3])})")
        if v["exp"]:
            src += f" · example p. {v['exp']}"
        more = "".join(f"<p><b>{DICT_NAMES.get(a, a)}:</b> {html.escape(t)}</p>"
                       for a, t in v["full"].items())
        stage_label = {"foundation": "Foundation", "reading": "Reading", "rare": "Rare"}[c["stage"]]
        note = Note(
            model=MODEL, due=c["pos"],
            fields=[f"word:{v['tib']}", v["tib"], v["wylie"], html.escape(v["gloss"]), ex, src,
                    more, stage_label, f"p. {v['first']}", str(v["freq"])],
            tags=[section_tag(v["sec"]), freq_tag(rank[v["id"]], v["freq"]),
                  f"stage::{ {'foundation': '2-foundation', 'reading': '3-reading', 'rare': '4-rare'}[c['stage']] }"],
        )
        deck.add_note(note)
        if c["stage"] == "rare":
            for card in note.cards:
                card.suspend = True

    OUT.parent.mkdir(exist_ok=True)
    genanki.Package(deck).write_to_file(str(OUT))
    print(f"{len(deck.notes)} notes -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
