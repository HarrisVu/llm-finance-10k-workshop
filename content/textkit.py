"""Helper functions for the 10-K workshop notebooks.

The notebooks write the short steps out in full so that you can read them. The three longer
routines live here so that every notebook uses exactly the same code.

1. extract_item1a_section() finds the Risk Factors section (Item 1A) in a cleaned 10-K.
2. split_paragraphs() splits Item 1A into paragraphs without dropping any text.
3. wordpiece() splits text into the sub-word tokens that BERT-style language models read.

The section finder and the paragraph splitter are the ones used to build the workshop data.
The WordPiece routine follows the BERT tokenizer for uncased models.
"""
import re
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

# ----------------------------------------------------------------------------------------
# The ten-word teaching list used in the lecture's cleaning experiment.
# It is a list for illustration, not a research measure.
# ----------------------------------------------------------------------------------------
WORDS = ["war", "wars", "military", "geopolitical", "terrorism", "terrorist", "terrorists",
         "sanctions", "invasion", "hostilities"]



def check(label, mine, expected, digits=None):
    """Print OK when a number you computed equals the stored result, and stop with an error otherwise.

    digits rounds your number first, because the stored results are rounded.
    """
    shown = round(mine, digits) if digits is not None else mine
    if shown != expected:
        raise AssertionError(f"{label}. You computed {shown}, and the stored result is {expected}.")
    print(f"OK   {label}: {shown}")


def load_item1a():
    """The Item 1A text of the 60 filings, one row per filing, with each firm's group."""
    import pandas as pd
    firms = pd.read_csv(DATA / "firms.csv")
    item = pd.read_csv(DATA / "item1a.csv.gz")
    return item.merge(firms[["firm_id", "name", "group"]], on="firm_id")


def count_words(text):
    """Words as the workshop counts them. Split on spaces, strip punctuation from each piece,
    and skip pieces that were only punctuation, such as a lone dash."""
    return sum(1 for w in text.split() if re.sub(r"[^\w\s]", "", w))


# ----------------------------------------------------------------------------------------
# 1. Finding Item 1A in a Loughran-McDonald cleaned 10-K
# ----------------------------------------------------------------------------------------
REGEX_HEADER_END = re.compile(r"</Header>", re.IGNORECASE)
REGEX_ITEM1A_HEAD = re.compile(
    r"(?:^|\n|\|)[\s\|]*ITEM[\s\|]*1[\s\|]*A[\s\|]*[.:)\-–—]?[\s\|]*RISK[\s\|]*FACTORS?",
    re.IGNORECASE
)
REGEX_ITEM1A_HEAD_GENERIC = re.compile(
    r"(?:^|\n|\|)[\s\|]*ITEM[\s\|]*1[\s\|]*A\b[\s\|]*[.:)\-–—]?",
    re.IGNORECASE
)
REGEX_ITEM1A_END = re.compile(
    r"(?:^|\n|\|)[\s\|]*(?:ITEM[\s\|]*1[\s\|]*B\b|"
    r"ITEM[\s\|]*2[\s\|]*[.:)\-]?[\s\|]*PROPERT|"
    r"ITEM[\s\|]*3[\s\|]*[.:)\-]?[\s\|]*LEGAL|"
    r"ITEM[\s\|]*4[\s\|]*[.:)\-]?[\s\|]*(?:MINE|SUBMISSION|REMOVED|RESERVED)|"
    r"ITEM[\s\|]*7A?\b[\s\|]*[.:)\-]?[\s\|]*(?:MANAGEMENT|QUANTITATIVE)|"
    r"ITEM[\s\|]*8[\s\|]*[.:)\-]?[\s\|]*FINANCIAL|"
    r"PART[\s\|]*II+\b)",
    re.IGNORECASE
)
MIN_SECTION_WORDS = 100


def strip_header(text):
    """Drop the header block that the cleaned files carry above the filing text."""
    m = REGEX_HEADER_END.search(text)
    return text[m.end():] if m else text


def extract_item1a_section(text):
    """Return the Item 1A (Risk Factors) part of a cleaned 10-K, or None.

    The rule looks for a heading such as "ITEM 1A. RISK FACTORS" and stops at the next
    item heading, such as "ITEM 1B" or "ITEM 2. PROPERTIES". A match shorter than 100 words
    is usually a line in the table of contents, so the search moves on to the next match.
    """
    text = strip_header(text)
    for pattern in (REGEX_ITEM1A_HEAD, REGEX_ITEM1A_HEAD_GENERIC):
        for head in pattern.finditer(text):
            remaining_text = text[head.start():]
            end_match = REGEX_ITEM1A_END.search(remaining_text, 1)
            section_text = remaining_text[:end_match.start()] if end_match else remaining_text
            if len(section_text.split()) >= MIN_SECTION_WORDS:
                return section_text.strip()
    return None


# ----------------------------------------------------------------------------------------
# 2. Paragraphs
# ----------------------------------------------------------------------------------------
MIN_PARA_WORDS = 20
TERMINAL = ".;:!?\"')"
LINE_MODE_SHARE = 0.4


def split_paragraphs(section, min_words=MIN_PARA_WORDS):
    """Split Item 1A into paragraphs without dropping any text.

    Most cleaned filings hold one paragraph per line. A few wrap each paragraph over many
    short lines with a blank line between paragraphs. When at least 40 percent of lines end
    in sentence punctuation the section is read one paragraph per line, and otherwise it is
    split on blank lines.

    A piece that ends without sentence punctuation is joined to the next piece when that one
    starts in lower case, which repairs sentences broken by a page break. Pieces shorter
    than min_words, such as headings and page numbers, are attached to the start of the next
    piece, so a heading stays with the paragraph it introduces.
    """
    lines = [" ".join(ln.split()) for ln in section.split("\n")]
    nonblank = [ln for ln in lines if ln]
    if not nonblank:
        return []
    end_share = sum(ln[-1] in TERMINAL for ln in nonblank) / len(nonblank)
    if end_share >= LINE_MODE_SHARE:
        units = nonblank
    else:
        units = [" ".join(b.split()) for b in re.split(r"\n\s*\n", section)]
        units = [u for u in units if u]
    blocks = []
    for u in units:
        if blocks and blocks[-1][-1] not in TERMINAL and (u[0].islower() or u[0] in ".,;:)"):
            blocks[-1] = blocks[-1] + " " + u
        else:
            blocks.append(u)
    paras, carry = [], ""
    for b in blocks:
        merged = (carry + " " + b).strip() if carry else b
        if len(merged.split()) < min_words:
            carry = merged
            continue
        paras.append(merged)
        carry = ""
    if carry:
        if paras:
            paras[-1] = paras[-1] + " " + carry
        else:
            paras.append(carry)
    return paras


# ----------------------------------------------------------------------------------------
# 3. WordPiece, the sub-word tokenizer of BERT
# ----------------------------------------------------------------------------------------
def load_vocab(path=DATA / "bert_vocab.txt"):
    """The 30,522 entries of the bert-base-uncased vocabulary, as a dictionary."""
    with open(path, encoding="utf-8") as f:
        return {line.rstrip("\n"): i for i, line in enumerate(f)}


def _is_punct(ch):
    cp = ord(ch)
    if 33 <= cp <= 47 or 58 <= cp <= 64 or 91 <= cp <= 96 or 123 <= cp <= 126:
        return True
    return unicodedata.category(ch).startswith("P")


def basic_tokens(text):
    """First pass of BERT for uncased models. Lower case, drop accents, split off punctuation."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    out = []
    for w in text.split():
        cur = ""
        for ch in w:
            if _is_punct(ch):
                if cur:
                    out.append(cur)
                out.append(ch)
                cur = ""
            else:
                cur += ch
        if cur:
            out.append(cur)
    return out


def wordpiece(text, vocab, max_chars=100):
    """Second pass. Split each word into the longest pieces found in the vocabulary.

    A piece that continues a word carries the prefix ##, so "geopolitical" becomes
    "geo", "##pol", "##itical".
    """
    pieces = []
    for tok in basic_tokens(text):
        if len(tok) > max_chars:
            pieces.append("[UNK]")
            continue
        start, sub, bad = 0, [], False
        while start < len(tok):
            end, cur = len(tok), None
            while start < end:
                s = tok[start:end] if start == 0 else "##" + tok[start:end]
                if s in vocab:
                    cur = s
                    break
                end -= 1
            if cur is None:
                bad = True
                break
            sub.append(cur)
            start = end
        pieces.extend(["[UNK]"] if bad else sub)
    return pieces
