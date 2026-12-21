"""Step 2: segment the text into words, build the vocabulary with glosses.

Inputs : data/pages.json, Tibetan-English dictionaries (see DICT_DIR)
Outputs: data/vocab.json     every word: freq, first page, section, example, gloss
         data/reader.json    every page as a list of [surface, word-id] for the reader
         data/stats.json     coverage numbers
"""
import json
import re
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path

warnings.filterwarnings("ignore")
import pyewts  # noqa: E402
from botok import WordTokenizer  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from sections import SECTIONS, section_for  # noqa: E402
from overrides import GLOSS as GLOSS_OVERRIDES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DICT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dictionaries"

# Order = preference for the short gloss. Rangjung Yeshe is compiled largely
# from Nyingma texts like this one, so it goes first.
DICTS = [
    ("RY", "02-RangjungYeshe"),
    ("IW", "08-IvesWaldo"),
    ("84k", "43-84000Dict"),
    ("Hop", "01-Hopkins2015"),
    ("JV", "07-JimValby"),
    ("Ber", "03-Berzin"),
    ("Verb", "26-Verbinator"),
]

# Grammatical particles: studied as grammar, not as vocabulary cards.
PARTICLES = set("""
ཀྱི་ གྱི་ གི་ འི་ ཡི་ ཀྱིས་ གྱིས་ གིས་ ས་ ཡིས་ ལ་ དུ་ ཏུ་ སུ་ རུ་ ར་ ན་ ནས་ ལས་ དང་ ཀྱང་ ཡང་ འང་
ཏེ་ དེ་ སྟེ་ ལ་མ་ པར་ ཅིང་ ཞིང་ ཤིང་ ཅེས་ ཞེས་ ཤེས་ ཅེ་ན་ ཞེ་ན་ ཤེ་ན་ ཀྱིན་ གྱིན་ གིན་ ནོ་ ཏོ་ དོ་ འོ་ གོ་ ངོ་ བོ་ མོ་ རོ་ ལོ་ སོ་
པ་ བ་ པོ་ བོ་ མ་ མི་ མེད་ ཡིན་ མིན་ ཡོད་ འདུག་ ཅིག་ ཞིག་ ཤིག་ གམ་ ངམ་ འམ་ ཏམ་ ནམ་ བམ་ མམ་ རམ་ ལམ་ སམ་ དམ་
རྣམས་ དག་ ཚོ་ ཅན་ ལྡན་ བཞིན་ ན་རེ་ ཀྱང་ ཙམ་ བས་ པས་ ལགས་ གང་ ཅི་ སུ་ ཇི་ ནི་ ཏོ་ཅོ་ གཞིན་
""".split())

POS_SKIP = {"PUNCT", "NUM", "SYM", "NON_WORD", "BO_NUM"}


def clean_gloss(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace(" ; ", "; ")
    return s


def load_dicts():
    out = defaultdict(dict)  # wylie -> {abbr: text}
    for abbr, fn in DICTS:
        p = DICT_DIR / fn
        if not p.exists():
            print(f"  (missing dictionary {fn})", file=sys.stderr)
            continue
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "|" not in line or line.startswith("#"):
                continue
            head, gloss = line.split("|", 1)
            head = head.strip().rstrip("/").strip()
            gloss = clean_gloss(gloss.replace("\\n", " "))
            if not gloss:
                continue
            d = out[head]
            d[abbr] = (d[abbr] + " / " + gloss) if abbr in d else gloss
    return out


def key_of(tok) -> str:
    """Dictionary form of a token. Affixes (འི ས ར འམ འང འོ) are already split off
    by botok; its `lemma` field is unreliable for ས-final words (ཆོས -> ཆོ), so the
    surface form is used, which also keeps verb tenses (བྱེད / བྱས) apart."""
    k = (tok.text_cleaned or tok.text).strip().replace("།", "").strip()
    k = re.sub(r"་+$", "", k)
    if tok.affix and tok.lemma:          # a split-off particle: use its canonical form
        k = tok.lemma.rstrip("་")
    return k + "་" if k else ""


def is_tibetan_word(k: str) -> bool:
    return bool(re.search(r"[\u0F40-\u0FBC]", k))


def lookup(w2: str, dicts):
    """Try the word, then common variants (verbal noun ending, root)."""
    cands = [w2]
    if re.search(r" (pa|ba|po|bo|ma|mo)$", w2):
        cands.append(re.sub(r" (pa|ba|po|bo|ma|mo)$", "", w2))
    else:
        cands += [w2 + " pa", w2 + " ba"]
    if re.search(r"[sr]( pa| ba)?$", w2):          # past-tense ས / terminative ར
        root = re.sub(r"[sr]( pa| ba)?$", "", w2)
        cands += [root, root + " ba", root + " pa"]
    for c in cands:
        if c in dicts:
            return c, dicts[c]
    return None, {}


NOISE = [
    r"\b(trans|intr|tr)\. ?v\.;?", r"\b(ft|pf|imp|fut|past|pres)\. of\s*;?", r"\bSyn\b\.?",
    r"\babbr\. of\b", r"^\s*See\b", r"\bsee\s*\.", r"\[R\]", r"\[IW\]", r"\[JV\]", r"\bSK\b",
]


WYLIE_HINT = re.compile(r"(\w'\w|\b(pa|ba|po|nas|kyi|gyi|gi|kyis|gyis|la|du|tu|dang|med|yod|yin|byed|dag|kyang|ste|te|zhing|nyid|rang|bzhin|dngos|'i|su)\b|^x\b|\bx\s|\bex\b|\bh\.|\bimp\.|\bp\.|\bf\.|\bvi\.|\bvt\.)")


def short(gloss: str, n=110) -> str:
    """Pick the clean English senses out of a (often very noisy) dictionary entry."""
    g = re.sub(r"\{[^}]*\}", "", gloss)
    for pat in NOISE:
        g = re.sub(pat, "", g)
    chunks = re.split(r"\s*(?:;|/|\d\)|\. (?=[A-Z0-9]))\s*", g)
    good, seen = [], set()
    for c in chunks:
        c = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", c).strip(" ,.:;-")
        if not c or len(c) > 45 or WYLIE_HINT.search(c) or not re.search(r"[a-zA-Z]", c):
            continue
        if c.lower() in seen:
            continue
        seen.add(c.lower())
        good.append(c)
        if sum(len(x) + 2 for x in good) > n * 0.8:
            break
    if good:
        return "; ".join(good)
    return short_raw(gloss, n)


def short_raw(gloss: str, n=110) -> str:
    g = re.sub(r"\{[^}]*\}", "", gloss)       # drop embedded wylie refs
    for pat in NOISE:
        g = re.sub(pat, "", g)
    g = re.sub(r"(\s*[;,.]\s*){2,}", "; ", g)
    g = re.sub(r"\(\s*\)", "", g)
    g = re.sub(r"\s+", " ", g).strip(" ;,.")
    g = re.sub(r"^(\d\)\s*)", "", g)
    if len(g) > n:
        cut = g[:n]
        for sep in ["; ", ", ", " "]:
            i = cut.rfind(sep)
            if i > 40:
                cut = cut[:i]
                break
        g = cut + " …"
    return g


def main():
    pages = json.loads((DATA / "pages.json").read_text())
    pages = [p for p in pages if p["page"] and p["page"].isdigit()]
    print("tokenizing", len(pages), "pages ...", file=sys.stderr)
    wt = WordTokenizer()
    conv = pyewts.pyewts()
    print("loading dictionaries ...", file=sys.stderr)
    dicts = load_dicts()
    canon_cache = {}

    def wylie(k):
        return re.sub(r"\s+", " ", conv.toWylie(k).strip().rstrip("/").strip())

    def canon(k):
        """Repair stems damaged by affix splitting (མཐ་ <- མཐའི, སྒོར་ -> སྒོ)."""
        if k in canon_cache:
            return canon_cache[k]
        out = k
        if not lookup(wylie(k), dicts)[1]:
            stem = k.rstrip("་")
            for cand in (stem + "འ་", stem[:-1] + "་" if stem.endswith(("ར", "ས")) else None):
                if cand and lookup(wylie(cand), dicts)[1]:
                    out = cand
                    break
        canon_cache[k] = out
        return out

    words = {}           # key -> info
    order = []           # ids by first occurrence
    reader = []
    total_tokens = 0
    freq = Counter()

    for p in pages:
        pno = int(p["page"])
        toks = wt.tokenize(p["text"], split_affixes=True)
        line = []
        for t in toks:
            surface = t.text
            if t.chunk_type != "TEXT" or t.pos in POS_SKIP:
                line.append([surface, -1])
                continue
            k = key_of(t)
            if is_tibetan_word(k):
                k = canon(k)
            if not is_tibetan_word(k):
                line.append([surface, -1])
                continue
            if k not in words:
                words[k] = {
                    "id": len(order), "tib": k, "freq": 0, "pages": set(),
                    "first": pno, "pos": t.pos, "ex": None,
                }
                order.append(k)
            w = words[k]
            w["freq"] += 1
            w["pages"].add(pno)
            freq[k] += 1
            total_tokens += 1
            line.append([surface, w["id"]])
        reader.append({"page": pno, "pdf": p["pdf"], "toks": line})

    # example sentence = the shad-delimited clause around the first occurrence
    clause_index = {}
    for r in reader:
        clause, ids = [], []
        for surf, wid in r["toks"]:
            clause.append(surf)
            if wid >= 0:
                ids.append(wid)
            if "།" in surf:
                text = "".join(clause).strip()
                for i in ids:
                    # prefer a full clause (30–160 chars); keep a short one only as fallback
                    if 30 <= len(text) < 160 and (i not in clause_index or len(clause_index[i][0]) < 30):
                        clause_index[i] = (text, r["page"])
                    elif i not in clause_index and 8 < len(text) < 160:
                        clause_index[i] = (text, r["page"])
                clause, ids = [], []

    vocab = []
    glossed = 0
    for k in order:
        w = words[k]
        wy = wylie(k)
        found, entries = lookup(wy, dicts)
        if entries:
            glossed += 1
        first_src = next((a for a, _ in DICTS if a in entries), None)
        sec = section_for(w["first"])
        ex = clause_index.get(w["id"])
        vocab.append({
            "id": w["id"],
            "tib": k,
            "wylie": wy,
            "freq": w["freq"],
            "npages": len(w["pages"]),
            "first": w["first"],
            "sec": SECTIONS.index(sec),
            "pos": w["pos"],
            "particle": k in PARTICLES,
            "gloss": GLOSS_OVERRIDES.get(k) or (short(entries[first_src]) if first_src else ""),
            "src": "checked" if k in GLOSS_OVERRIDES else (first_src or ""),
            "full": {a: entries[a][:600] for a, _ in DICTS if a in entries},
            "ex": ex[0] if ex else "",
            "exp": ex[1] if ex else None,
        })

    # stats
    content = [v for v in vocab if not v["particle"]]
    by_freq = sorted(content, key=lambda v: -v["freq"])
    content_tokens = sum(v["freq"] for v in content)
    particle_tokens = total_tokens - content_tokens
    cov = {}
    run = 0
    for i, v in enumerate(by_freq, 1):
        run += v["freq"]
        if i in (100, 250, 500, 1000, 1500, 2000, 3000, 4000, 5000):
            cov[i] = round(100 * (run + particle_tokens) / total_tokens, 1)
    stats = {
        "pages": len(pages),
        "tokens": total_tokens,
        "distinct_words": len(vocab),
        "particles_share_pct": round(100 * particle_tokens / total_tokens, 1),
        "with_gloss": glossed,
        "freq_ge2": sum(1 for v in content if v["freq"] >= 2),
        "freq_ge3": sum(1 for v in content if v["freq"] >= 3),
        "freq_ge5": sum(1 for v in content if v["freq"] >= 5),
        "hapax": sum(1 for v in content if v["freq"] == 1),
        "coverage_pct_top_n_plus_particles": cov,
    }
    (DATA / "vocab.json").write_text(json.dumps(vocab, ensure_ascii=False))
    (DATA / "reader.json").write_text(json.dumps(reader, ensure_ascii=False, separators=(",", ":")))
    (DATA / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1))
    print(json.dumps(stats, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main()
