"""Instructor only. Builds content/data/ from the local workshop kit and checks it.

Needs the local folders below and is not for students. It reads D:/Data and never writes there.
It aborts unless the bundled text reproduces, filing by filing, the counts that
practical_10k/cleaning_demo.py wrote to outputs/cleaning_demo_filings.csv, and unless the
paragraph splitter reproduces practical_10k/data/paragraphs.csv exactly.
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT.parent / "practical_10k"
OUT = ROOT / "content" / "data"
sys.path.insert(0, str(ROOT / "content"))
import textkit as T  # noqa: E402

BERT = Path.home() / ".cache/huggingface/hub/models--bert-base-uncased/snapshots"
LIST = set(T.WORDS)
SUBSTR = re.compile("|".join(sorted(T.WORDS, key=len, reverse=True)))
PUNCT = re.compile(r"[^\w\s]")
FAILED = []


def check(cond, msg):
    if not cond:
        FAILED.append(msg)
        print("CHECK FAILED", msg)


def pipelines(item1a):
    toks = PUNCT.sub(" ", item1a.lower()).split()
    return {"careful_hits": sum(t in LIST for t in toks),
            "no_lowercase_hits": sum(t in LIST for t in PUNCT.sub(" ", item1a).split()),
            "punctuation_kept_hits": sum(t in LIST for t in item1a.lower().split()),
            "substring_match_hits": len(SUBSTR.findall(item1a.lower())),
            "careful_tokens": len(toks)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    firms = pd.read_csv(KIT / "data" / "firms.csv")
    files = pd.read_csv(KIT / "_cache" / "filings_2021_2023.csv")
    stats = pd.read_csv(KIT / "outputs" / "cleaning_demo_filings.csv")
    paras_ref = pd.read_csv(KIT / "data" / "paragraphs.csv")

    rows, para_rows = [], []
    for _, f in firms.iterrows():
        for y in (2021, 2023):
            hit = files[(files.cik == f.cik) & (files.fdate == f[f"filing_date_{y}"])]
            check(len(hit) == 1, f"{f.firm_id} {y} matches {len(hit)} files")
            raw = open(hit.path.iloc[0], encoding="utf-8", errors="replace").read()
            item1a = T.extract_item1a_section(raw)
            check(item1a is not None, f"{f.firm_id} {y} has no Item 1A")
            rows.append({"firm_id": f.firm_id, "year": y, "text": item1a})
            ref = stats[(stats.firm_id == f.firm_id) & (stats.year == y)].iloc[0]
            for k, v in pipelines(item1a).items():
                check(int(ref[k]) == v, f"{f.firm_id} {y} {k} {v} against {ref[k]}")
            for i, p in enumerate(T.split_paragraphs(item1a), start=1):
                para_rows.append({"para_id": f"{f.firm_id}_{y}_{i:03d}", "words": T.count_words(p), "text": p})
            if f.firm_id == "XOM" and y == 2021:
                # Plain text, not gzip. JupyterLite reads .csv.gz and .txt.gz as text and corrupts them.
                with open(OUT / "xom_2021_lm_cleaned.txt", "w", encoding="utf-8", newline="\n") as g:
                    g.write(raw)
                full = T.strip_header(raw)
                toks = PUNCT.sub(" ", full.lower()).split()
                check(sum(t in LIST for t in toks) == int(ref.whole_filing_hits), "XOM 2021 whole-filing hits")
                check(len(toks) == round(ref.whole_filing_hits / ref.whole_filing_per1000 * 1000),
                      "XOM 2021 whole-filing tokens")

    item = pd.DataFrame(rows)
    with open(OUT / "item1a.csv", "w", encoding="utf-8", newline="") as g:
        item.to_csv(g, index=False, lineterminator="\n")
    back = pd.read_csv(OUT / "item1a.csv")
    check(back.text.tolist() == item.text.tolist(), "item1a.csv does not round-trip")
    back = (OUT / "xom_2021_lm_cleaned.txt").read_text(encoding="utf-8")
    check(T.extract_item1a_section(back) == item.query("firm_id == 'XOM' and year == 2021").text.iloc[0],
          "xom_2021_lm_cleaned.txt does not give the bundled Item 1A")

    p = pd.DataFrame(para_rows)
    check(len(p) == len(paras_ref), f"{len(p)} paragraphs against {len(paras_ref)}")
    m = p.merge(paras_ref[["para_id", "words", "text"]], on="para_id", suffixes=("", "_ref"))
    check(len(m) == len(paras_ref), "paragraph ids differ")
    check((m.words == m.words_ref).all() and (m.text == m.text_ref).all(), "paragraph text differs")

    for name in ("firms.csv", "llm_labels.csv", "llm_labels_second.csv", "hand_label_set.csv"):
        shutil.copy(KIT / "data" / name, OUT / name)
    shutil.copy(KIT / "prompt.txt", OUT / "prompt.txt")
    shutil.copy(KIT / "outputs" / "cleaning_demo.json", OUT / "cleaning_demo.json")
    shutil.copy(KIT / "outputs" / "cleaning_demo_filings.csv", OUT / "filing_stats.csv")
    shutil.copy(KIT / "outputs" / "summary.json", OUT / "practical_summary.json")
    shutil.copy(sorted(BERT.iterdir())[-1] / "vocab.txt", OUT / "bert_vocab.txt")

    html = (ROOT / "instructor" / "xom_2021_item1a_raw_excerpt.html").read_text(encoding="utf-8").rstrip("\n")
    check(hashlib.sha256(html.encode()).hexdigest()[:16] == "236b6e8b72f5c5b3", "HTML excerpt changed")
    (OUT / "xom_2021_item1a_raw.html").write_text(html, encoding="utf-8")
    meta = {
        "source": "https://www.sec.gov/Archives/edgar/data/34088/000003408821000012/xom-20201231.htm",
        "what": "Exxon Mobil 10-K for fiscal 2020, filed 24 February 2021, main HTML document",
        "retrieved": "2026-12-07",
        "document_characters": 6179560,
        "document_html_tags": 115775,
        "excerpt_start_character": 423668,
        "excerpt_end_character": 430341,
    }
    check(meta["excerpt_end_character"] - meta["excerpt_start_character"] == len(html), "excerpt offsets")
    json.dump(meta, open(OUT / "xom_2021_item1a_raw.json", "w"), indent=1)

    for f in sorted(OUT.iterdir()):
        print(f"{f.stat().st_size:>10,}  {f.name}")
    print(f"{sum(f.stat().st_size for f in OUT.iterdir()):>10,}  total")
    if FAILED:
        sys.exit(f"{len(FAILED)} checks failed")
    print("All checks passed.")


if __name__ == "__main__":
    main()
