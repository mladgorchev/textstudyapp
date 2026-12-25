# ཀུན་བཟང་བླ་མའི་ཞལ་ལུང་ — vocabulary & reading plan

A study system for reading Patrul Rinpoche's *Kunzang Lamé Shelung* (*The Words of My Perfect Teacher*)
in Tibetan, built from the Sera Jey 2023 edition (434 printed pages).

**Live page:** served from `docs/` (Vercel config in `vercel.json`: no build step, output directory `docs`).

## What you get (`docs/`, served by GitHub Pages)

| File | What it is |
|---|---|
| `Kunzang_Lamai_Shelung_vocab.apkg` | Anki deck: 6,256 vocabulary cards, ordered so new cards follow the book |
| `index.html` | Study companion: daily plan, glossed reader (tap any word), grammar notes |

## The method

The text has 106,000 words but only 6,500 different ones, and particles are ~39% of everything.

| Stage | Cards | Why |
|---|---|---|
| 1 · Foundation | 300 | the most frequent words in the whole book → ~70% of the text (with particles) |
| 2 · Reading | 3,657 | every other word that occurs 2+ times, **in order of first appearance** |
| 3 · Rare | 2,299 | words that occur once: in the deck but **suspended**, glossed in the reader |

Vocabulary only: particles and function words get no cards (there is a short reference in the page's Grammar tab).

Daily session (~45 min at 20 new cards/day, 246 days for the whole book):
1. Anki reviews · 2. today's new cards · 3. read today's pages in `study.html` · 4. copy & contemplate one sentence.

### Anki setup
Import the `.apkg` → deck options: **New cards/day = 20** (same as the plan), max reviews = 9999,
new card order **Sequential / deck order**. Optionally enable FSRS. Tags: `KZ::p065-3-the-defects-…`
(chapter), `freq::top100…top2000`, `stage::…`. Re-importing a rebuilt deck keeps your review history.

## Rebuilding

```
pip install -r requirements.txt     # also needs poppler-utils (pdftotext)
scripts/fetch_dictionaries.sh
./build.sh
```

The source PDF is not in the repository (the edition is © Sera Jey Rigzod Chenmo). The extracted
text is in `data/pages.json`, so `./build.sh` works without it; to re-extract, put the PDF at
`source/kunzang_lamai_shelung.pdf`.

Pipeline: `extract.py` (PDF → clean text; repairs doubled vowel signs, strips headers/footnotes)
→ `build_vocab.py` (botok segmentation, frequencies, examples, glosses)
→ `build_plan.py` (learning order, page readiness) → `build_anki.py` → `build_app.py`.

Hand-edited files: `scripts/grammar.py` (grammar reference in the page), `scripts/overrides.py` (checked glosses for
common words), `scripts/focus.py` (study focus per section), `scripts/sections.py` (outline).

## Caveats
- Segmentation is automatic (botok) — a few words are split or joined wrongly; glosses are the
  first matching dictionary entry (Rangjung Yeshe first), so check the "More dictionary entries"
  section on the back of a card when a gloss looks odd. Fixes go in `overrides.py`.
- Dictionary data © its respective authors; book text © Sera Jey Rigzod Chenmo. For personal study.
