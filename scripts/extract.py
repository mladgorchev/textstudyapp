"""Step 1: extract clean Tibetan text, page by page, from the PDF.

Output: data/pages.json  ->  [{"pdf": 12, "page": 3, "text": "..."}]

The InDesign export doubles many vowel signs (མའིི -> མའི) and justification
inserts stray spaces inside words; both are repaired here. Running headers,
page numbers, footnotes (variant readings) and footnote markers are removed.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "source" / "kunzang_lamai_shelung.pdf"
OUT = ROOT / "data" / "pages.json"

TIB_DIGITS = str.maketrans("༠༡༢༣༤༥༦༧༨༩", "0123456789")
VOWEL = "\u0F71-\u0F84\u0F86\u0F87"  # combining marks


def page_count() -> int:
    info = subprocess.run(["pdfinfo", str(PDF)], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", info).group(1))


def raw_page(n: int) -> str:
    return subprocess.run(
        ["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(PDF), "-"],
        capture_output=True, text=True,
    ).stdout


def normalize(t: str) -> str:
    t = t.replace("\u0F0C", "\u0F0B")              # non-breaking tsheg -> tsheg
    t = re.sub(r"[”“\"]", "", t)                    # footnote anchors
    t = re.sub(r"(?<=[\u0F40-\u0FBC])\d+", "", t)  # footnote numbers glued to words
    t = re.sub(rf"([{VOWEL}])\1+", r"\1", t)        # doubled vowel signs
    # spaces that are not next to a shad are layout artefacts
    t = re.sub(r"(?<![།༎༔ ])[ ]+(?![།༎༔ ])(?=[\u0F40-\u0FBC\u0F0B])", "", t)
    t = re.sub(rf"(?<=[\u0F0B ])[{VOWEL}]+", "", t)  # orphan vowels after tsheg/space
    t = re.sub(rf"^[{VOWEL}]+", "", t)
    t = re.sub(r"[ ]+", " ", t)
    return t.strip()


def parse_page(n: int, raw: str):
    lines = raw.split("\n")
    # printed page number: last non-empty line
    nonempty = [i for i, l in enumerate(lines) if l.strip()]
    if not nonempty:
        return None
    page_no = None
    last = lines[nonempty[-1]].strip()
    if re.fullmatch(r"\d+|[ivxlc]+", last):
        page_no = last
        lines = lines[: nonempty[-1]]
    # running header: first non-empty line, heavily indented
    for i, l in enumerate(lines):
        if l.strip():
            if len(l) - len(l.lstrip()) >= 15:
                lines = lines[i + 1:]
            break
    body = []
    for l in lines:
        s = l.strip()
        if not s:
            continue
        if re.match(r"^\d+\s", s):          # footnote line (variant readings)
            continue
        if re.fullmatch(r"[\d\s.]+", s):
            continue
        body.append(s)
    # join lines: a line ending in a shad keeps a space, otherwise glue
    text = ""
    for s in body:
        if text and not text.endswith((" ", "།")):
            text += s
        else:
            text += (" " if text else "") + s
    return {"pdf": n, "page": page_no, "text": normalize(text)}


def main():
    pages = []
    total = page_count()
    for n in range(1, total + 1):
        p = parse_page(n, raw_page(n))
        if p and p["text"]:
            pages.append(p)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(pages, ensure_ascii=False, indent=0))
    print(f"{len(pages)} pages -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
