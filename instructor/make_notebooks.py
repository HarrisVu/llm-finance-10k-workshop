"""Instructor only. Writes the eight notebooks in content/.

Every number in the notebook text is filled in from content/data/cleaning_demo.json or
content/data/practical_summary.json when this script runs, so the prose cannot drift from the
results. The code cells compute every number again from the bundled text and stop if a
result differs from the stored one.

Run from the repository root.
    python instructor/make_notebooks.py
"""
import json
import re
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
J = json.loads((CONTENT / "data" / "cleaning_demo.json").read_text())
S = json.loads((CONTENT / "data" / "practical_summary.json").read_text())
P = J["pipelines"]
C = J["conversion"]
A = J["artifacts"]
TOK = J["tokenization"]
TOP = dict(J["substring_false_hits_top"])
_HTML = (CONTENT / "data" / "xom_2021_item1a_raw.html").read_text(encoding="utf-8")
TAG_SHARE = 100 * sum(len(t) for t in re.findall(r"<[^>]+>", _HTML)) / len(_HTML)
KIT = {"kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"},
       "language_info": {"name": "python"}}


def n(x):
    """A count with a thousands separator."""
    return f"{x:,}"


def pct_less(a, b):
    """How many percent smaller a is than b, rounded."""
    return round(100 * (1 - a / b))


def md(text):
    return nbf.v4.new_markdown_cell(text.strip("\n"))


def code(text):
    return nbf.v4.new_code_cell(text.strip("\n"))


def raises(cell):
    """Mark a cell that is meant to fail, so automatic test runs carry on past it."""
    cell.metadata["tags"] = ["raises-exception"]
    return cell


def see(text):
    return md("**What you should see.** " + text.strip())


def write(name, cells):
    nb = nbf.v4.new_notebook()
    nb.cells = cells
    nb.metadata = KIT
    nbf.write(nb, CONTENT / name)
    print("wrote", name, len(cells), "cells")


HOW_TO_RUN = """**How to run this notebook.** Click a grey code cell and press Shift and Enter together. The cell runs, its output appears below it, and the cursor moves to the next cell. Run the cells in order from the top, because later cells use names that earlier cells create. If something breaks, choose Kernel and then Restart Kernel and Run All Cells."""

FETCH = """if sys.platform == "emscripten" and not Path("textkit.py").exists():
    # Browser version only. Some browsers keep the notebook's files away from Python,
    # so this block copies them in from the website once. On your own computer it is skipped.
    import js, pyodide.http
    site = str(js.location.href).split("/extensions/")[0]
    listing = json.loads(await (await pyodide.http.pyfetch(site + "/api/contents/data/all.json")).string())
    for name in ["textkit.py"] + [f["path"] for f in listing["content"]]:
        Path(name).parent.mkdir(exist_ok=True)
        Path(name).write_bytes(await (await pyodide.http.pyfetch(site + "/files/" + name)).bytes())"""

SETUP = """# Setup. Load the tools and the data that this notebook uses.
import gzip, json, re, sys
from collections import Counter
from pathlib import Path

""" + FETCH + """

import pandas as pd
sys.path.insert(0, ".")      # look for Python files in this notebook's folder, where textkit.py sits
import textkit as T          # the workshop's helper functions, in the file textkit.py

DATA = Path("data")
LECTURE = json.loads((DATA / "cleaning_demo.json").read_text())   # the results shown on the lecture slides
pd.set_option("display.max_colwidth", 120)
print("Setup OK")"""

SETUP_SEE = see("""The words "Setup OK". In the browser version the first run takes up to a minute, because the browser downloads Python and pandas. Later cells run quickly.""")

CAREFUL = """# The careful cleaning rule of the lecture, in three steps.
PUNCT = re.compile(r"[^\\w\\s]")      # any character that is not a letter, a digit, or a space

def careful_tokens(text):
    text = text.lower()              # 1. lower case, so "War" and "war" are the same word
    text = PUNCT.sub(" ", text)      # 2. replace punctuation with a space, so "war," becomes "war"
    return text.split()              # 3. split on spaces into a list of words

def count_hits(tokens):
    return sum(t in T.WORDS for t in tokens)   # how many words in the list are geopolitical terms"""


# =========================================================================================
# 00. Python primer
# =========================================================================================
def primer():
    c = [md(f"""# Python primer for the 10-K workshop

This notebook teaches the Python you need for the workshop notebooks, in about 25 minutes. It assumes you have never written code. Each step explains one idea, shows it in a code cell, and ends with a short exercise. The answers are at the bottom.

{HOW_TO_RUN}

A cell that shows `[*]` on its left is still running. A number such as `[3]` means it has finished. You can do this primer before the workshop, at your own pace."""),

         md("""## Step 0. Get the data ready

Run the cell below first. It does nothing visible on your own computer. In the browser version it copies the workshop files to where Python can read them, which takes a few seconds."""),
         code("""import json, sys
from pathlib import Path

""" + FETCH + """
print("Data folder found:", Path("data").is_dir())"""),
         see("""The line `Data folder found: True`."""),

         md("""## Step 1. Python as a calculator

Type a calculation into a cell and run it. Python prints the result of the last line. The sign `*` multiplies and `/` divides. The calculation below is the measure used all through the workshop, the number of hits per 1,000 words."""),
         code("""1000 * 30 / 12000"""),
         see("""The number 2.5. A filing with 30 hits in 12,000 words has 2.5 hits per 1,000 words."""),
         md("""**Exercise 1.** A filing has 9,000 words and 12 hits. Write the calculation of hits per 1,000 words in the cell below and run it."""),
         code("""# Exercise 1. Your calculation here.
"""),

         md("""## Step 2. Variables

A variable is a name that holds a value. The `=` sign stores the value on the right under the name on the left. After that, the name stands for the value. `print()` shows several values on one line."""),
         code("""firm = "XOM"          # text goes inside quotes
words = 12000
hits = 30
rate = 1000 * hits / words
print(firm, rate)"""),
         see("""The line `XOM 2.5`. The name `rate` now holds 2.5, and later cells can use it."""),
         md("""**Exercise 2.** Change `hits` to 45 in the cell above and rerun the cell. What happens to `rate`?"""),

         md("""## Step 3. Strings

A string is a piece of text inside quotes. Strings come with tools that you call with a dot. `.lower()` returns the text in lower case. The word `in` asks whether one piece of text appears inside another, and the answer is `True` or `False`. `.split()` cuts the text at every space and returns the pieces."""),
         code("""sentence = "War in Ukraine and new Sanctions could disrupt our supply chain."
print(sentence.lower())
print("war" in sentence)            # False, because the sentence has "War" with a capital W
print("war" in sentence.lower())    # True
print(sentence.split())"""),
         see("""The sentence in lower case, then `False` and `True`, then a list of the words. Look at the last word. It is `chain.` with the full stop attached. Notebook 2 shows why that matters."""),
         md("""**Exercise 3.** Test whether the word `"sanctions"` appears in `sentence`, first in the original sentence and then after `.lower()`."""),
         code("""# Exercise 3. Your code here.
"""),

         md("""## Step 4. Lists and loops

A list holds several values inside square brackets. A `for` loop runs the indented lines once for each value in the list. The indentation, four spaces, tells Python which lines belong to the loop. `len()` counts the items in a list."""),
         code("""terms = ["war", "sanctions", "invasion", "military"]
print(len(terms), "terms")
for t in terms:
    print(t, t in sentence.lower())"""),
         see("""The line `4 terms`, then one line for each term with `True` or `False`."""),

         md("""## Step 5. Making decisions with if

`if` runs the indented lines only when a condition is true. The loop below goes through the words of the sentence and adds one to a counter each time a word is in the list. `+=` means add to the value already there."""),
         code("""count = 0
for w in sentence.lower().split():
    if w in terms:
        count += 1
        print("found", w)
print("hits:", count)"""),
         see("""It finds `war` and `sanctions`. The sentence also says "supply chain." and other words, and none of them is in the list."""),
         md("""**Exercise 4.** Add `"ukraine"` to the list `terms` in Step 4, run Step 4 and Step 5 again, and check that the count rises by one."""),

         md("""## Step 6. Functions

A function packs a few lines under one name so that you can reuse them. `def` starts the function, the names in brackets are its inputs, and `return` gives back the result. You then call the function with the inputs in brackets."""),
         code("""def rate_per_1000(hits, words):
    return 1000 * hits / words

print(rate_per_1000(30, 12000))
print(rate_per_1000(12, 9000))"""),
         see("""2.5 and then 1.33. The same two lines of arithmetic now serve any filing."""),

         md("""## Step 7. Dictionaries

A dictionary stores pairs of a key and a value inside curly brackets. You look up a value by its key in square brackets. The workshop uses dictionaries to count how often each word appears."""),
         code("""hits_by_term = {"war": 3, "sanctions": 5, "military": 1}
print(hits_by_term["sanctions"])
hits_by_term["invasion"] = 2          # add a new pair
print(hits_by_term)"""),
         see("""The number 5, then the dictionary with four pairs."""),

         md("""## Step 8. Reading a table with pandas

pandas is the Python library for tables, much like a dataset in Stata. `import pandas as pd` loads it under the short name `pd`. `pd.read_csv()` reads a CSV file into a table called a DataFrame. `.shape` gives the number of rows and columns, and `.head()` shows the first rows."""),
         code("""import pandas as pd
firms = pd.read_csv("data/firms.csv")
print(firms.shape)
firms.head()"""),
         see("""`(30, 10)`, which means 30 firms and 10 columns, and then a table of the first five firms."""),

         md("""## Step 9. Selecting rows and columns

Square brackets select. `firms["name"]` is one column. `firms[firms["group"] == "supply"]` keeps the rows where the condition is true. Two equals signs ask a question, while one equals sign stores a value."""),
         code("""supply = firms[firms["group"] == "supply"]
print(len(supply), "supply-chain firms")
supply[["firm_id", "name", "sic"]]"""),
         see("""Ten semiconductor and motor-vehicle firms with their industry codes."""),
         md("""**Exercise 5.** Show the firms in the `"domestic"` group instead."""),
         code("""# Exercise 5. Your code here.
"""),

         md("""## Step 10. Summarising by group

`.groupby()` splits the table into groups and summarises each one, like `collapse (mean) ..., by(...)` in Stata. The file `filing_stats.csv` holds one row for each of the 60 filings. The cell below gives the average number of Item 1A words by group and year."""),
         code("""stats = pd.read_csv("data/filing_stats.csv")
stats.groupby(["group", "year"])["item1a_words"].mean().round()"""),
         see("""Six averages, one for each group and year. The Risk Factors sections grew between 2021 and 2023 for the direct-exposure and supply-chain firms and shrank a little for the utilities."""),

         md("""## Step 11. Reading an error message

Errors are normal. Python stops and prints a message whose last line says what went wrong. Run the cell below. It asks for a column that does not exist."""),
         raises(code("""stats["item1a_word"]""")),
         see("""A long red message that ends in `KeyError: 'item1a_word'`. A `KeyError` means the name in square brackets is not a column. Here the column is called `item1a_words`. A `NameError` means you used a variable that has not been created yet, which usually means a cell above was not run."""),

         md("""## Answers

**1.** `1000 * 12 / 9000` gives 1.33.

**2.** `rate` becomes 3.75.

**3.** `"sanctions" in sentence` is `False`, because the sentence has a capital S. `"sanctions" in sentence.lower()` is `True`.

**4.** After you add `"ukraine"`, the count rises from 2 to 3.

**5.** `firms[firms["group"] == "domestic"]` shows ten utilities.

You are ready for the workshop. Open `01_raw_10k.ipynb` next."""),
         ]
    write("00_python_primer.ipynb", c)


# =========================================================================================
# 01. The raw 10-K
# =========================================================================================
def raw():
    xom_share = 100 * C["XOM_2021_net_bytes"] / C["XOM_2021_gross_bytes"]
    c = [md(f"""# 1. What a 10-K looks like before cleaning

A 10-K is the annual report that every US listed firm files with the Securities and Exchange Commission (SEC). The SEC's EDGAR system stores each filing as one large file that holds the report, its exhibits (attached documents such as contracts), the XBRL financial data, and the formatting code. This notebook opens one filing, Exxon Mobil's 10-K filed in February 2021, and measures how little of the raw file is text that a reader would see.

{HOW_TO_RUN}"""),
         code(SETUP), SETUP_SEE,

         md("""## Step 1. Open the raw HTML

The main document of a modern 10-K is a web page written in HTML. Text sits between tags such as `<div>` and `<span>`, and each tag carries formatting instructions. The file `xom_2021_item1a_raw.html` is a short excerpt of Exxon Mobil's main document, the first part of its Risk Factors section, saved exactly as EDGAR serves it. The cell below prints its first 700 characters."""),
         code("""html = (DATA / "xom_2021_item1a_raw.html").read_text(encoding="utf-8")
meta = json.loads((DATA / "xom_2021_item1a_raw.json").read_text())
print(meta["source"])
print(len(html), "characters in the excerpt")
print()
print(html[:700])"""),
         see("""The address of the filing on EDGAR, then a block of tags and style instructions. The words "ITEM 1A. RISK FACTORS" appear only after a long run of formatting code."""),

         md("""## Step 2. Measure how much of the excerpt is text

A regular expression is a search pattern. The pattern `<[^>]+>` means a `<`, then any characters other than `>`, then a `>`, which is exactly one HTML tag. Deleting every match leaves the text a reader sees."""),
         code("""TAG = re.compile(r"<[^>]+>")
tags = TAG.findall(html)
text_only = TAG.sub(" ", html)
print(len(tags), "tags")
print(f"{100 * len(''.join(tags)) / len(html):.1f} percent of the characters are inside tags")
print()
print(" ".join(text_only.split())[:400])"""),
         see(f"""{TAG_SHARE:.0f} percent of the characters in this short excerpt are tags, even though the excerpt is mostly prose. The text after the tags are removed reads as normal English, apart from codes such as `&#8217;`, which stands for a curly apostrophe. Notebook 2 deals with those."""),
         md("""The excerpt is the cleanest part of the filing. The whole main document runs to millions of characters, as the next cell shows, and most of it is formatting and tagged financial data."""),
         code("""print(f"{meta['document_characters']:,} characters in the whole main document")
print(f"{meta['document_html_tags']:,} HTML tags in it")"""),

         md(f"""## Step 3. Compare the raw submission with the cleaned text

Loughran and McDonald publish a cleaned version of every 10-K, with the HTML, the XBRL data, the images, and the exhibits removed. Each cleaned file starts with a block called `FileStats` that records the size of the raw submission (`GrossFileSize`) and of the cleaned text (`NetFileSize`), in bytes. The file `filing_stats.csv` holds these numbers for all 60 filings of the workshop."""),
         code("""stats = pd.read_csv(DATA / "filing_stats.csv")
xom = stats.query("firm_id == 'XOM' and year == 2021").iloc[0]
print(f"Raw submission  {xom.GrossFileSize:>12,} bytes")
print(f"Cleaned text    {xom.NetFileSize:>12,} bytes")
print(f"Share that is text: {100 * xom.NetFileSize / xom.GrossFileSize:.2f} percent")
T.check("Exxon Mobil 2021 raw bytes", int(xom.GrossFileSize), LECTURE["conversion"]["XOM_2021_gross_bytes"])
T.check("Exxon Mobil 2021 cleaned bytes", int(xom.NetFileSize), LECTURE["conversion"]["XOM_2021_net_bytes"])"""),
         see(f"""About {C['XOM_2021_gross_bytes'] / 1e6:.1f} million bytes in the raw submission and about {C['XOM_2021_net_bytes'] / 1e6:.2f} million in the cleaned text, so only {xom_share:.1f} percent of the raw file is text. The two lines that start with OK confirm that your numbers equal the lecture's."""),

         md("""## Step 4. Repeat for all 60 filings

A share for one firm could be unusual, so the cell below computes the same share for every filing and reports the median, the middle value. It also reports how much of each raw file is HTML code and how many exhibits each filing attaches."""),
         code("""share_text = 100 * stats.NetFileSize / stats.GrossFileSize
share_html = 100 * stats.HTML_Chars / stats.GrossFileSize
T.check("Median share of the raw file that is text, percent", share_text.median(), LECTURE["conversion"]["median_net_over_gross_pct"], 2)
T.check("Smallest share, percent", share_text.min(), LECTURE["conversion"]["min_net_over_gross_pct"], 2)
T.check("Largest share, percent", share_text.max(), LECTURE["conversion"]["max_net_over_gross_pct"], 2)
T.check("Median share that is HTML code, percent", share_html.median(), LECTURE["conversion"]["median_html_share_of_gross_pct"], 1)
T.check("Median number of exhibits", stats.N_Exhibits.median(), LECTURE["conversion"]["median_exhibits"])"""),
         see(f"""Five lines that start with OK. The median filing is {C['median_net_over_gross_pct']} percent text, and no filing exceeds {C['max_net_over_gross_pct']} percent. HTML code alone takes {C['median_html_share_of_gross_pct']} percent of the median raw file. Whoever cleans the filings decides what the remaining 98 percent was, so the cleaning step is part of the research design."""),

         md("""## Step 5. Look at the cleaned file

The cleaned Exxon Mobil file is bundled in compressed form. The cell below opens it and prints its first lines. The header holds the `FileStats` block and the SEC's own description of the filing, and the report itself starts after the line `</Header>`."""),
         code("""raw = gzip.open(DATA / "xom_2021_lm_cleaned.txt.gz", "rt", encoding="utf-8").read()
print(raw[:900])"""),
         see("""The `FileStats` block with the two sizes you used in Step 3, then the SEC header with the firm's name, industry code, and fiscal year end."""),

         md(f"""## Step 6. Find how much of the report is Risk Factors

The workshop measures geopolitical risk in Item 1A, Risk Factors, where firms must describe the main risks they face. The rest of the 10-K describes the business, the accounts, and the exhibits. The cell below compares the words in Item 1A with the words in the whole cleaned filing."""),
         code("""share_1a = 100 * stats.item1a_words / stats.full_words
T.check("Median words in Item 1A", int(stats.item1a_words.median()), LECTURE["conversion"]["median_item1a_words"])
T.check("Median words in the whole filing", int(stats.full_words.median()), LECTURE["conversion"]["median_full_words"])
T.check("Median share of the filing's words in Item 1A, percent", share_1a.median(), LECTURE["conversion"]["median_item1a_share_of_words_pct"], 1)"""),
         see(f"""The median Item 1A has {n(C['median_item1a_words'])} words, against {n(C['median_full_words'])} in the whole filing, so Risk Factors is about {C['median_item1a_share_of_words_pct']} percent of the report. A measure computed on the whole filing therefore mostly measures other sections. Notebook 7 shows what that does to the results."""),

         md("""## Step 7. Load the 60 Risk Factors sections

The file `item1a.csv.gz` holds the Item 1A text of all 60 filings, one row per filing, already cut out of the cleaned files. The helper `T.load_item1a()` reads it and adds each firm's name and group. Notebook 2 shows how the section is cut out."""),
         code("""item = T.load_item1a()
item["words"] = item.text.str.split().str.len()
print(item.shape)
item[["firm_id", "name", "group", "year", "words"]].head(6)"""),
         see("""`(60, 6)`, one row for each firm and year, and the first six filings with their word counts."""),

         md("""## What you learned

1. A raw 10-K is mostly formatting code, financial data, and exhibits. The median filing is under 2 percent text.
2. Risk Factors is under a tenth of the words in the report.
3. Every number above was computed from the bundled files and matched against the lecture's results.

Next, open `02_cleaning.ipynb`."""),
         ]
    write("01_raw_10k.ipynb", c)


# =========================================================================================
# 02. Cleaning
# =========================================================================================
def cleaning():
    careful = P["careful"]
    c = [md(f"""# 2. Cleaning, from raw text to words you can count

Cleaning turns a raw filing into a list of words that a counting rule can use. Every step is a choice, and each choice changes the measure. This notebook walks through the steps on Exxon Mobil's 2021 filing and then applies them to all 60 filings.

{HOW_TO_RUN}"""),
         code(SETUP), SETUP_SEE,

         md("""## Step 1. Turn HTML into text

Two things must go. The tags carry formatting only, so they are deleted. The codes such as `&#8217;` are called HTML entities, and each one stands for a character. Python's `html.unescape()` turns them back into the characters they stand for."""),
         code("""import html as htmllib

raw_html = (DATA / "xom_2021_item1a_raw.html").read_text(encoding="utf-8")
no_tags = re.sub(r"<[^>]+>", " ", raw_html)
text = " ".join(htmllib.unescape(no_tags).split())
print(text[:330])"""),
         see("""The opening of Exxon Mobil's Risk Factors as plain text. "ExxonMobil's" now has a proper apostrophe."""),

         md(f"""## Step 2. Compare with the published cleaned text

The workshop's text comes from the Loughran and McDonald cleaned files, which made different choices. The cell below prints the same opening sentence from the bundled Item 1A text."""),
         code("""item = T.load_item1a()
xom = item.query("firm_id == 'XOM' and year == 2021").text.iloc[0]
print(xom[:330])"""),
         see(f"""The same sentence, but "ExxonMobil s" has a lone `s` where the apostrophe was. The cleaning replaced the curly apostrophe with a space. Across the 60 sections this leaves {n(A['bare_s_tokens'])} lone `s` words, about {A['bare_s_per1000']} per 1,000 words. A word list that looks for "Russia's" will never find it in this text."""),
         code("""lone_s = sum(sum(w.lower() == "s" for w in t.split()) for t in item.text)
T.check("Lone s words in the 60 sections", lone_s, LECTURE["artifacts"]["bare_s_tokens"])"""),

         md("""## Step 3. Cut out Item 1A

The helper `T.extract_item1a_section()` looks for a heading such as "ITEM 1A. RISK FACTORS" and stops at the next item, such as "ITEM 1B" or "ITEM 2. PROPERTIES". The table of contents also contains the words "Item 1A. Risk Factors", so the rule skips any match shorter than 100 words. The cell below runs it on the whole cleaned Exxon Mobil file and checks that it gives the bundled section."""),
         code("""raw = gzip.open(DATA / "xom_2021_lm_cleaned.txt.gz", "rt", encoding="utf-8").read()
section = T.extract_item1a_section(raw)
print(len(raw.split()), "words in the cleaned filing")
print(len(section.split()), "words in Item 1A")
print("Same as the bundled Item 1A:", section == xom)
print()
print(section[:200])
print("...")
print(section[-200:])"""),
         see("""Tens of thousands of words in the filing, about three thousand in Item 1A, and `True`. The section starts at the Risk Factors heading and ends just before the next item."""),

         md(f"""## Step 4. Find the leftovers inside Item 1A

A cut-out section still carries pieces of the printed page, such as "Table of Contents" links repeated at the top of every page and lines that hold only a page number. These are not risk disclosures, and they add words to the denominator of a rate. The cell below counts both across the 60 sections."""),
         code("""toc = item.text.apply(lambda t: len(re.findall(r"table of contents", t, flags=re.I)))
page = item.text.apply(lambda t: len(re.findall(r"(?m)^\\s*\\d{1,3}\\s*$", t)))
T.check("Sections with a Table of Contents line", int((toc > 0).sum()), LECTURE["artifacts"]["filings_with_toc_in_item1a"])
T.check("Table of Contents lines in all sections", int(toc.sum()), LECTURE["artifacts"]["toc_lines_in_item1a"])
T.check("Sections with page-number lines", int((page > 0).sum()), LECTURE["artifacts"]["filings_with_page_number_lines"])"""),
         see(f"""{A['filings_with_toc_in_item1a']} of the 60 sections repeat "Table of Contents", {n(A['toc_lines_in_item1a'])} times in total, and {A['filings_with_page_number_lines']} contain page-number lines. These words are few next to the section's thousands, so the workshop leaves them in. A rate built on short paragraphs would be hit harder."""),

         md("""## Step 5. The careful cleaning rule

Counting needs words in one standard form. The careful rule of the lecture takes three steps. It lowers the case, so "War" and "war" count as one word. It replaces punctuation with a space, so "war," becomes "war". It then splits the text at spaces. The cell below defines the rule and a counter for the ten-word teaching list, and shows both on one sentence."""),
         code(CAREFUL + """

print(T.WORDS)
example = "Russia's invasion of Ukraine, the war, and new sanctions raise geopolitical risk."
print(careful_tokens(example))
print("hits:", count_hits(careful_tokens(example)))"""),
         see("""The ten words of the list, then the sentence as a list of clean words, and 4 hits, from invasion, war, sanctions, and geopolitical. "Russia's" became two words, `russia` and `s`."""),

         md(f"""## Step 6. Apply the rule to all 60 sections

The cell below applies the rule to every section, counts the hits, and divides by the number of words. The rate per 1,000 words lets a long section and a short one be compared."""),
         code("""item["tokens"] = item.text.apply(careful_tokens)
item["n_words"] = item.tokens.str.len()
item["hits"] = item.tokens.apply(count_hits)
item["per_1000"] = 1000 * item.hits / item.n_words
T.check("Hits in all 60 sections", int(item.hits.sum()), LECTURE["pipelines"]["careful"]["total_hits"])
T.check("Mean hits per 1,000 words", item.per_1000.mean(), LECTURE["pipelines"]["careful"]["mean_per1000"], 3)
item[["firm_id", "year", "n_words", "hits", "per_1000"]].sort_values("per_1000", ascending=False).head(8)"""),
         see(f"""{n(careful['total_hits'])} hits and a mean of {careful['mean_per1000']:.2f} hits per 1,000 words, the first row of the lecture's table. The eight filings with the highest rates follow."""),

         md(f"""## Step 7. What the careful rule still gets wrong

Replacing punctuation with a space also splits "U.S." into `u` and `s`. After the careful rule the 60 sections hold {n(A['bare_s_after_punct_removal'])} lone `s` words, against {n(A['bare_s_tokens'])} before it. This does not matter for the ten-word list, which has no short words. It would matter for a list that contains "US" or for a model that reads word order. Every cleaning rule fixes one problem and can create another, so check the output by reading it."""),
         code("""after = sum(t.count("s") for t in item.tokens)
T.check("Lone s words after the careful rule", after, LECTURE["artifacts"]["bare_s_after_punct_removal"])
print(careful_tokens("The U.S. government imposed sanctions."))"""),

         md("""## What you learned

1. Converting HTML to text is a choice, and the published cleaned files replace apostrophes with spaces.
2. Item 1A is cut out with a heading rule that must skip the table of contents.
3. The careful rule lowers case, removes punctuation, and splits on spaces. On the 60 sections it finds the lecture's hits exactly.

Next, open `03_tokenization.ipynb`."""),
         ]
    write("02_cleaning.ipynb", c)


# =========================================================================================
# 03. Tokenization
# =========================================================================================
def tokenization():
    c = [md(f"""# 3. Tokenization, what counts as a word

A token is the unit a method counts or reads. For a word list the token is a word. A language model such as BERT reads sub-word pieces instead, taken from a fixed vocabulary. This notebook runs BERT's tokenizer, called WordPiece, on the workshop text and shows two things that follow for research.

{HOW_TO_RUN}"""),
         code(SETUP), SETUP_SEE,

         md("""## Step 1. Words for a word list

The careful rule of Notebook 2 gives the words that a word list counts. The example sentence below is from the lecture, and its "s" after "Russia" comes from the cleaned files."""),
         code("""PUNCT = re.compile(r"[^\\w\\s]")
example = LECTURE["tokenization"]["example"]
words = PUNCT.sub(" ", example.lower()).split()
print(example)
print(words)
T.check("Words in the example", words, LECTURE["tokenization"]["example_words_wordlist"])"""),
         see("""Fourteen lower-case words with no punctuation, the same list as on the lecture slide."""),

         md("""## Step 2. Load BERT's vocabulary

BERT is a language model published by Google in 2018. Its uncased version has a fixed vocabulary of 30,522 pieces, bundled here as `bert_vocab.txt`. Common words are whole entries. Rare words must be built from smaller pieces, and a piece that continues a word starts with `##`."""),
         code("""vocab = T.load_vocab()
T.check("Entries in the vocabulary", len(vocab), LECTURE["tokenization"]["vocab_size"])
print("war" in vocab, "sanctions" in vocab, "geopolitical" in vocab)"""),
         see("""The vocabulary size, then `True True False`. "War" and "sanctions" are whole entries, while "geopolitical" is not."""),

         md("""## Step 3. Check the tokenizer on a published example

Before trusting code that copies a published method, test it on an example whose answer is published. The Hugging Face documentation splits "I have a new GPU!" into seven pieces with this vocabulary."""),
         code("""pieces = T.wordpiece("I have a new GPU!", vocab)
print(pieces)
T.check("The documented example", pieces, LECTURE["tokenization"]["documented_example"])"""),
         see("""`['i', 'have', 'a', 'new', 'gp', '##u', '!']`. "GPU" is not in the vocabulary, so it becomes `gp` and `##u`."""),

         md("""## Step 4. Tokenize the lecture sentence

Now run WordPiece on the example sentence and on each word of the teaching list."""),
         code("""pieces = T.wordpiece(example, vocab)
print(pieces)
T.check("WordPiece pieces of the example", pieces, LECTURE["tokenization"]["example_wordpiece"])
for w in T.WORDS:
    print(f"{w:<12}", T.wordpiece(w, vocab))"""),
         see("""The sentence in pieces. "geopolitical" becomes `geo`, `##pol`, and `##itical`, and the full stop becomes its own token. Nine of the ten list words are single pieces, and only "geopolitical" is split. A search for the token "geopolitical" in BERT's input would find nothing, because the model receives that word only in pieces."""),

         md(f"""## Step 5. Count tokens in a whole section

A model can read only a fixed number of tokens at once. For BERT the limit is 512, and two of those are taken by special markers, which leaves 510 for text. The cell below tokenizes Exxon Mobil's 2021 Item 1A and checks the count against the stored result for that filing."""),
         code("""item = T.load_item1a()
stats = pd.read_csv(DATA / "filing_stats.csv")
xom = item.query("firm_id == 'XOM' and year == 2021").text.iloc[0]
xom_pieces = T.wordpiece(xom, vocab)
stored = stats.query("firm_id == 'XOM' and year == 2021").wordpiece_tokens.iloc[0]
print(len(xom.split()), "words and", len(xom_pieces), "WordPiece tokens")
T.check("Exxon Mobil 2021 tokens", len(xom_pieces), int(stored))"""),
         see("""About 1.2 tokens for every word. The count equals the stored result for this filing."""),

         md(f"""## Step 6. What the length means for a model

The cell below reads the stored token counts of all 60 sections. Tokenizing every section in the browser would take a while, so the counts were computed in advance with the same code, and Step 5 checked one of them."""),
         code("""T.check("Tokens per word across the 60 sections", stats.wordpiece_tokens.sum() / stats.item1a_words.sum(), LECTURE["tokenization"]["tokens_per_word_item1a"], 3)
median_tokens = int(stats.wordpiece_tokens.median())
T.check("Median tokens in an Item 1A section", median_tokens, LECTURE["tokenization"]["median_item1a_tokens"])
T.check("Pieces of 510 tokens needed for the median section", -(-median_tokens // 510), LECTURE["tokenization"]["median_chunks_510"])"""),
         see(f"""The median section has {n(TOK['median_item1a_tokens'])} tokens, so BERT would need {TOK['median_chunks_510']} separate pieces to read it. A model that reads only the first 512 tokens sees the first few paragraphs and misses the rest. This is why the workshop labels paragraphs one at a time rather than whole sections."""),

         md("""## What you learned

1. A word list and a language model cut the same text into different units.
2. Test copied code on a published example before you trust it.
3. A Risk Factors section is far longer than BERT's 512-token limit, so the unit of analysis must be smaller than the section.

Next, open `04_word_list_measure.ipynb`."""),
         ]
    write("03_tokenization.ipynb", c)


# =========================================================================================
# 04. The word-list measure
# =========================================================================================
def wordlist():
    careful = P["careful"]
    gr = careful["group_rise"]
    c = [md(f"""# 4. A word-list measure of geopolitical risk

A word-list measure counts the terms from a fixed list and scales the count by the length of the text. It is transparent, cheap, and easy to replicate. This notebook builds the measure with the ten-word teaching list, compares the 2021 and 2023 filings, and tests a prediction written before looking at the data.

Russia invaded Ukraine on 24 February 2022. Every 2021 filing in the sample came before that date and every 2023 filing came after it. The 30 firms fall into three groups of ten. The direct-exposure group holds oil, defence, and aerospace firms, the supply-chain group holds semiconductor and vehicle makers, and the domestic group holds utilities.

{HOW_TO_RUN}"""),
         code(SETUP), SETUP_SEE,

         md("""## Step 1. Write down a prediction

Before you look at any result, decide which group should show the largest rise in geopolitical risk between the 2021 and 2023 filings, and which the smallest. Type your answer between the quotes and run the cell. Writing the prediction first stops the data from shaping it."""),
         code("""my_prediction = ""     # for example "largest rise for direct, smallest for domestic"
print("My prediction:", my_prediction or "not written yet")"""),

         md("""## Step 2. Build the measure for every filing

The cell repeats the careful rule from Notebook 2 and applies it to all 60 sections."""),
         code(CAREFUL + """

item = T.load_item1a()
item["tokens"] = item.text.apply(careful_tokens)
item["hits"] = item.tokens.apply(count_hits)
item["per_1000"] = 1000 * item.hits / item.tokens.str.len()
T.check("Hits in all 60 sections", int(item.hits.sum()), LECTURE["pipelines"]["careful"]["total_hits"])"""),
         see(f"""One OK line with {n(careful['total_hits'])} hits."""),

         md("""## Step 3. See which words drive the count

A measure that depends on one or two words is fragile. `Counter` counts how often each value appears in a list. The cell below counts each list word in each year."""),
         code("""by_year = {}
for year in (2021, 2023):
    tokens = [t for toks in item[item.year == year].tokens for t in toks]
    by_year[year] = Counter(t for t in tokens if t in T.WORDS)
pd.DataFrame(by_year).fillna(0).astype(int).sort_values(2023, ascending=False)"""),
         see("""A table of the ten words. "Sanctions", "geopolitical", and "terrorism" carry most hits. "Geopolitical" and "war" rise the most between 2021 and 2023, and "invasion" appears only in 2023."""),

         md("""## Step 4. Read the words in context

A count says nothing about meaning. "Sanctions" can mean measures against a country, trade laws that the firm must obey, or a penalty from a regulator. The function below prints each hit with the eight words on either side, which is called a keyword-in-context view."""),
         code("""def in_context(word, year=2023, show=6, width=8):
    shown = 0
    for _, r in item[item.year == year].iterrows():
        toks = r.tokens
        for i, t in enumerate(toks):
            if t == word and shown < show:
                print(f"{r.firm_id:<5}", " ".join(toks[max(0, i - width): i + width + 1]))
                shown += 1

in_context("sanctions")"""),
         see("""Six short snippets. Most describe sanctions laws that the firm must obey, which is a compliance risk as much as a geopolitical one. The word list counts every use alike, so decide for each snippet whether it describes geopolitical risk."""),
         md("""**Try it.** Run `in_context("military")` or `in_context("war", year=2021)` in a new cell. Do the snippets describe geopolitical risk?"""),

         md("""## Step 5. Compare the two years firm by firm

A pivot table puts each firm on one row, with the 2021 and 2023 rates side by side. The change is the 2023 rate minus the 2021 rate."""),
         code("""wide = item.pivot(index="firm_id", columns="year", values="per_1000")
wide["change"] = wide[2023] - wide[2021]
wide = wide.join(item.drop_duplicates("firm_id").set_index("firm_id")["group"])
T.check("Mean change per 1,000 words", wide.change.mean(), LECTURE["pipelines"]["careful"]["mean_rise_2021_2023"], 3)
T.check("Firms whose rate rose", int((wide.change > 0).sum()), LECTURE["pipelines"]["careful"]["firms_rising"])
wide.sort_values("change", ascending=False).round(2).head(10)"""),
         see(f"""The rate rises by {careful['mean_rise_2021_2023']:.2f} hits per 1,000 words on average, and {careful['firms_rising']} of the 30 firms rise. The table lists the ten largest rises."""),

         md("""## Step 6. Test the prediction by group

The cell below averages the change within each group and draws a bar chart."""),
         code("""import matplotlib.pyplot as plt

group_change = wide.groupby("group").change.mean()
for g, v in group_change.items():
    T.check(f"Mean change, {g} group", v, LECTURE["pipelines"]["careful"]["group_rise"][g], 3)

group_change.loc[["direct", "supply", "domestic"]].plot.bar(color=["#4C72B0", "#DD8452", "#55A868"], rot=0)
plt.ylabel("Change in hits per 1,000 words, 2021 to 2023")
plt.title("Ten-word list, change by group")
plt.show()"""),
         see(f"""The supply-chain group rises most, by {gr['supply']:.2f}, against {gr['direct']:.2f} for direct exposure and {gr['domestic']:.2f} for utilities. If you predicted the largest rise for the direct-exposure group, the prediction fails. Notebook 6 asks whether the measure or the prediction is wrong."""),

         md("""## What you learned

1. A word-list measure takes a few lines of code, and its result is easy to check.
2. A few words carry most of the hits, and a word such as "sanctions" has more than one meaning.
3. The measure rises after the invasion, and the order of the groups is not the one most people predict.

Next, open `05_model_labels.ipynb`."""),
         ]
    write("04_word_list_measure.ipynb", c)


# =========================================================================================
# 05. Language-model labels
# =========================================================================================
def labels():
    oc = S["overall_change"]["llm_share_pct"]
    cg = S["change_by_group"]["llm_share_pct"]
    ag = S["label_agreement"]
    fa = S["filter_audit"]
    c = [md(f"""# 5. Language-model labels, made in advance

A language model can read a paragraph and decide whether it describes a geopolitical risk, which a word list cannot do. Running a large model needs an internet connection and an API key, or a machine with a large graphics card, and a browser can do neither. The labels in this notebook were therefore made in advance and bundled with the workshop. You load them, check them, and turn them into a measure.

The labels come from Claude Sonnet 5.5, run on 8 November 2026 with the fixed instructions in `data/prompt.txt`. The model read each paragraph on its own and returned a label, a category, and a short quote from the paragraph as evidence.

{HOW_TO_RUN}"""),
         code(SETUP), SETUP_SEE,

         md("""## Step 1. Read the instructions the model received

The prompt is part of the method, exactly like a word list. A different prompt gives different labels, so a paper must report it in full."""),
         code("""print((DATA / "prompt.txt").read_text())"""),
         see("""The definition of a geopolitical risk, the categories, and the rules for the evidence quote."""),

         md(f"""## Step 2. Split Item 1A into paragraphs

The model labels paragraphs, not sections, because a section is too long to read in one pass (Notebook 3). The helper `T.split_paragraphs()` splits each section without dropping any text, and attaches short headings to the paragraph they introduce. Each paragraph gets an identifier such as `XOM_2021_003`, the third paragraph of Exxon Mobil's 2021 section."""),
         code("""item = T.load_item1a()
rows = []
for _, r in item.iterrows():
    for i, p in enumerate(T.split_paragraphs(r.text), start=1):
        rows.append({"para_id": f"{r.firm_id}_{r.year}_{i:03d}", "firm_id": r.firm_id, "year": r.year,
                     "group": r.group, "words": T.count_words(p), "text": p})
paras = pd.DataFrame(rows)
SUMMARY = json.loads((DATA / "practical_summary.json").read_text())   # the stored results of the workshop
T.check("Paragraphs in the 60 sections", len(paras), SUMMARY["corpus"]["paragraphs"])
paras.head(3)"""),
         see(f"""{n(S['corpus']['paragraphs'])} paragraphs and the first three rows of the table."""),

         md(f"""## Step 3. Load the labels

Labelling all {n(S['corpus']['paragraphs'])} paragraphs costs money and time. The workshop sent two kinds of paragraph to the model. The first kind is every paragraph that contains at least one term from a long research word list, {n(fa['flagged_paragraphs'])} paragraphs marked `flagged`. The second is a random draw of {fa['unflagged_sampled']} from the rest, marked `unflagged_random`, which tells us how much the filter misses."""),
         code("""lab = pd.read_csv(DATA / "llm_labels.csv", keep_default_na=False)
lab = lab.merge(paras, on="para_id")
pd.crosstab(lab.sample_stratum, lab.geo_risk, margins=True)"""),
         see(f"""Of the {n(fa['flagged_paragraphs'])} flagged paragraphs, the model calls {fa['flagged_labelled_yes']} geopolitical. Of the {fa['unflagged_sampled']} random unflagged paragraphs, it calls {fa['unflagged_sample_yes']} geopolitical."""),

         md("""## Step 4. Check the evidence

Each "yes" label carries a quote that must appear word for word in the paragraph and run to at most 30 words. A quote that is not in the paragraph would mean the model invented text. The cell below tests every quote and then prints three labelled paragraphs to read."""),
         code("""yes = lab[lab.geo_risk == "yes"]
in_text = yes.apply(lambda r: r.evidence in r.text, axis=1)
short = yes.evidence.str.split().str.len() <= 30
print(len(yes), "yes labels,", int(in_text.sum()), "quotes found in their paragraph,", int(short.sum()), "of 30 words or fewer")
for _, r in yes.sample(3, random_state=1).iterrows():
    print()
    print(r.para_id, "|", r.type)
    print("Evidence:", r.evidence)
    print("Paragraph:", r.text[:400], "...")"""),
         see("""Every quote is found in its paragraph and is short enough. Read the three examples and decide whether you agree with each label."""),

         md(f"""## Step 5. Turn labels into a measure

The model measure of a filing is the percent of its Item 1A words that fall in paragraphs labelled geopolitical. Only flagged paragraphs count as "yes", so that every filing is measured the same way. The unflagged paragraphs were labelled only in a random sample, which is fine for estimating misses but cannot enter a filing's measure."""),
         code("""paras = paras.merge(lab[["para_id", "sample_stratum", "geo_risk"]], on="para_id", how="left")
paras["yes_words"] = paras.words.where((paras.sample_stratum == "flagged") & (paras.geo_risk == "yes"), 0)
filing = paras.groupby(["firm_id", "year", "group"])[["words", "yes_words"]].sum().reset_index()
filing["model_pct"] = 100 * filing.yes_words / filing.words
filing.sort_values("model_pct", ascending=False).head(8).round(2)"""),
         see("""The eight filings with the largest share of geopolitical text. Defence and oil firms lead, followed by a chip maker and a truck maker."""),

         md("""## Step 6. Compare 2021 with 2023

The Wilcoxon signed-rank test asks whether the firm-level changes are centred above zero, without assuming they are normally distributed. It comes from the scipy library."""),
         code("""from scipy import stats as st

wide = filing.pivot(index="firm_id", columns="year", values="model_pct")
wide["change"] = wide[2023] - wide[2021]
wide = wide.join(filing.drop_duplicates("firm_id").set_index("firm_id")["group"])
stored = SUMMARY["overall_change"]["llm_share_pct"]
T.check("Mean change, percentage points", wide.change.mean(), stored["mean"], 3)
T.check("Firms whose share rose", int((wide.change > 0).sum()), stored["firms_rising"])
T.check("Wilcoxon p-value", st.wilcoxon(wide.change).pvalue, stored["wilcoxon_p"], 4)
for g, v in wide.groupby("group").change.mean().items():
    T.check(f"Mean change, {g} group", v, SUMMARY["change_by_group"]["llm_share_pct"][g]["mean"], 3)"""),
         see(f"""The share of geopolitical text rises by {oc['mean']:.1f} percentage points, {oc['firms_rising']} of 30 firms rise, and the p-value is {oc['wilcoxon_p']}. By group, the supply-chain firms rise by {cg['supply']['mean']:.1f} points against {cg['direct']['mean']:.1f} for direct exposure and {cg['domestic']['mean']:.1f} for utilities. The model measure gives the same order of groups as the word list in Notebook 4."""),

         md("""## Step 7. Would the model give the same labels again?

A model's answer can change from one run to the next. A second, separate run labelled 100 of the paragraphs without seeing the first labels. Cohen's kappa measures agreement beyond what chance would give, where 1 means perfect agreement and 0 means chance."""),
         code("""second = pd.read_csv(DATA / "llm_labels_second.csv", keep_default_na=False)
m = lab[["para_id", "geo_risk"]].merge(second[["para_id", "geo_risk"]], on="para_id", suffixes=("_1", "_2"))
a, b = (m.geo_risk_1 == "yes").astype(int), (m.geo_risk_2 == "yes").astype(int)
agree = (a == b).mean()
chance = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
kappa = (agree - chance) / (1 - chance)
T.check("Paragraphs labelled twice", len(m), SUMMARY["label_agreement"]["paragraphs"])
T.check("Agreement, percent", 100 * agree, SUMMARY["label_agreement"]["agree_pct"], 1)
T.check("Cohen's kappa", kappa, SUMMARY["label_agreement"]["cohen_kappa"], 3)"""),
         see(f"""The two runs agree on {ag['agree_pct']:.0f} of {ag['paragraphs']} paragraphs, a kappa of {ag['cohen_kappa']:.2f}. This measures stability, not accuracy. Two runs of one model can agree and both be wrong, and Notebook 6 compares the model with human reading."""),

         md("""## What you learned

1. A language-model label is a measurement, and the prompt, the model, and the date belong in the paper.
2. Labels can be checked mechanically, for example by testing that every evidence quote exists.
3. The model measure rises after the invasion, and its group order matches the word list.

Next, open `06_validation.ipynb`."""),
         ]
    write("05_model_labels.ipynb", c)


# =========================================================================================
# 06. Validation
# =========================================================================================
def validation():
    fa = S["filter_audit"]
    c = [md(f"""# 6. Validation, does the measure capture what it claims?

A measure is valid when it moves with the thing it claims to measure and not with something else. No single test proves validity. This notebook runs four checks that a referee would ask for. They cover your own reading of the text, the precision of each word, what the filter misses, and whether the measures agree on which firms carry the most risk.

{HOW_TO_RUN}"""),
         code(SETUP), SETUP_SEE,

         md("""## Step 1. Rebuild the paragraphs, the labels, and the word-list hits

This cell repeats the steps of Notebooks 4 and 5 in one go, so that this notebook can run on its own."""),
         code(CAREFUL + """

item = T.load_item1a()
rows = []
for _, r in item.iterrows():
    for i, p in enumerate(T.split_paragraphs(r.text), start=1):
        rows.append({"para_id": f"{r.firm_id}_{r.year}_{i:03d}", "firm_id": r.firm_id, "year": r.year,
                     "group": r.group, "words": T.count_words(p), "text": p})
paras = pd.DataFrame(rows)
paras["hits"] = paras.text.apply(lambda t: count_hits(careful_tokens(t)))
lab = pd.read_csv(DATA / "llm_labels.csv", keep_default_na=False)
paras = paras.merge(lab[["para_id", "sample_stratum", "geo_risk", "type"]], on="para_id", how="left")
SUMMARY = json.loads((DATA / "practical_summary.json").read_text())
T.check("Paragraphs", len(paras), SUMMARY["corpus"]["paragraphs"])
T.check("Labelled paragraphs", int(paras.geo_risk.notna().sum()), SUMMARY["corpus"]["labelled_paragraphs"])"""),

         md("""## Step 2. Label ten paragraphs yourself

The definition is in `data/prompt.txt`. In short, a paragraph is geopolitical when it describes a risk from war, terrorism, sanctions, political instability abroad, or tension between states. Read each paragraph below and decide yes or no before you look at the model's answer."""),
         code("""hand = pd.read_csv(DATA / "hand_label_set.csv")
for _, r in hand.iterrows():
    print(f"[{r['item']}] {r.para_id}")
    print(r.text)
    print()"""),
         md("""Type your ten answers below, in order, as `"yes"` or `"no"`, and run the cell. It compares them with the model."""),
         code("""my_labels = ["", "", "", "", "", "", "", "", "", ""]     # for example ["yes", "no", ...]

hand["model"] = hand.para_id.map(lab.set_index("para_id").geo_risk)
hand["mine"] = my_labels
if "" in my_labels:
    print("Fill in all ten labels first.")
else:
    hand["agree"] = hand.mine == hand.model
    print(f"You agree with the model on {hand.agree.sum()} of 10 paragraphs.")
    print(hand[["item", "para_id", "mine", "model", "agree"]].to_string(index=False))"""),
         see("""Until you fill in the list, a reminder. After that, a count of agreements and a table. For each disagreement, decide whether the model made an error or whether you read the definition differently. Both happen, and the second kind means the definition needs work."""),

         md("""## Step 3. The precision of each word

Precision is the share of flagged paragraphs that really are geopolitical. The cell below takes the labelled paragraphs that contain each word of the teaching list and reports the share that the model labels geopolitical. A word with low precision adds noise to the measure."""),
         code("""labelled = paras[paras.geo_risk.isin(["yes", "no"])].copy()
labelled["tokens"] = labelled.text.apply(careful_tokens)
rows = []
for w in T.WORDS:
    has = labelled[labelled.tokens.apply(lambda toks: w in toks)]
    if len(has):
        rows.append({"word": w, "labelled paragraphs": len(has),
                     "percent geopolitical": round(100 * (has.geo_risk == "yes").mean())})
unlabelled_hits = int(((paras.hits > 0) & paras.geo_risk.isna()).sum())
print("Paragraphs with a list word but no model label:", unlabelled_hits)
pd.DataFrame(rows).sort_values("labelled paragraphs", ascending=False)"""),
         see("""Every paragraph with a list word has a model label, so the table covers them all. "War" and "terrorist" are almost always geopolitical. "Sanctions" is the weakest word, geopolitical in little more than half of its paragraphs, because firms also use it for trade laws they must obey and for penalties. Trimming the weakest words is one way to raise a list's precision."""),

         md(f"""## Step 4. What the filter misses

Precision says nothing about the paragraphs that the filter does not flag. The {fa['unflagged_sampled']} random unflagged paragraphs answer that question, because the model labelled them too. If few of them are geopolitical, the filter misses little."""),
         code("""from scipy import stats as st

rs = paras[paras.sample_stratum == "unflagged_random"]
yes_rs = int((rs.geo_risk == "yes").sum())
low, high = st.binomtest(yes_rs, len(rs)).proportion_ci(0.95)
print(f"{yes_rs} of {len(rs)} unflagged paragraphs are geopolitical, {100 * yes_rs / len(rs):.1f} percent")
print(f"95 percent interval {100 * low:.1f} to {100 * high:.1f} percent")
for _, r in rs[rs.geo_risk == "yes"].iterrows():
    print()
    print(r.para_id, r.type)
    print(r.text[:300], "...")"""),
         see(f"""{fa['unflagged_sample_yes']} of {fa['unflagged_sampled']}, about {fa['unflagged_yes_rate_pct']} percent, with an interval of {fa['unflagged_yes_rate_ci95_pct'][0]} to {fa['unflagged_yes_rate_ci95_pct'][1]} percent. Read the missed paragraphs and note which words a list would need to catch them."""),

         md("""## Step 5. Do the measures agree on which firms are riskiest?

Two measures of the same thing should rank firms in a similar order. The Spearman rank correlation compares orders rather than levels. It is the ordinary correlation of the two sets of ranks, so the cell below ranks each measure and correlates the ranks."""),
         code("""paras["yes_words"] = paras.words.where((paras.sample_stratum == "flagged") & (paras.geo_risk == "yes"), 0)
filing = paras.groupby(["firm_id", "year"]).agg(words=("words", "sum"), hits=("hits", "sum"),
                                               yes_words=("yes_words", "sum")).reset_index()
filing["model_pct"] = 100 * filing.yes_words / filing.words                 # the model measure of Notebook 5
item["n_words"] = item.text.apply(lambda t: len(careful_tokens(t)))
filing = filing.merge(item[["firm_id", "year", "n_words"]], on=["firm_id", "year"])
filing["list_per_1000"] = 1000 * filing.hits / filing.n_words               # the word-list measure of Notebook 4

f23 = filing[filing.year == 2023]
rho = f23.list_per_1000.rank().corr(f23.model_pct.rank())
print(f"Spearman rank correlation in 2023, word list against model: {rho:.2f}")
f23.sort_values("model_pct", ascending=False).head(6)[["firm_id", "list_per_1000", "model_pct"]].round(2)"""),
         see("""A positive correlation well above zero, so the two measures broadly agree on which firms are riskiest. Compare the top six firms under each measure. They overlap but are not the same, which matters for a regression that leans on the most exposed firms."""),

         md("""## Step 6. Questions a referee would ask

Each question names a threat to the design and a test that would address it.

1. **Is the change real or boilerplate?** Firms copy Item 1A from year to year. Compare the text of the two filings and count only new paragraphs.
2. **Is the prediction wrong or the measure?** The groups come from industry codes, not from measured exposure to Russia. Use sales or assets in Russia and Ukraine instead.
3. **Does the filter miss more in some groups?** The missed paragraphs in Step 4 may cluster in one group. Draw the random sample within each group.
4. **Is the model reading with hindsight?** The model was trained on text written after 2021. Test it on paragraphs whose labels a human made before 2022.
5. **Is the sample large enough?** With ten firms per group, only large differences between groups can be detected.

**Try it.** Pick one question and write two sentences on how you would test it with the data in this folder."""),

         md("""## What you learned

1. Your own reading is the first validation test, and disagreements show where the definition is unclear.
2. Precision by word shows where a word list's errors come from.
3. A random sample of unflagged text estimates what the filter misses.
4. Rank correlations show whether two measures agree on the firms that matter.

Next, open `07_looks_right_but_wrong.ipynb`."""),
         ]
    write("06_validation.ipynb", c)


# =========================================================================================
# 07. Looks right, but is wrong
# =========================================================================================
def traps():
    careful, whole, nocase, punct, sub = (P[k] for k in ("careful", "whole_filing", "no_lowercase",
                                                          "punctuation_kept", "substring_match"))
    false_total = J["substring_false_hits_total"]
    c = [md(f"""# 7. Code that looks right but is wrong

Every cell in this notebook runs without an error and returns a number that looks reasonable. Each number is wrong. The errors come from not knowing the data, not from bad Python, so no error message will warn you. Each trap follows the same four steps.

1. **The code.** A line that many people would write.
2. **The result.** A plausible number.
3. **The diagnosis.** How to see that the number is wrong.
4. **The fix.** The correct code and a check against the lecture's results.

The careful result for all traps is the lecture's first row, {n(careful['total_hits'])} hits in the 60 Risk Factors sections, or {careful['mean_per1000']:.2f} per 1,000 words.

{HOW_TO_RUN}"""),
         code(SETUP), SETUP_SEE,
         code(CAREFUL + """

item = T.load_item1a()
stats = pd.read_csv(DATA / "filing_stats.csv")
item["tokens"] = item.text.apply(careful_tokens)
item["n_words"] = item.tokens.str.len()
item["hits"] = item.tokens.apply(count_hits)
item["per_1000"] = 1000 * item.hits / item.n_words
T.check("Careful hits, the correct answer", int(item.hits.sum()), LECTURE["pipelines"]["careful"]["total_hits"])"""),

         # ----- Trap 1
         md("""## Trap 1. Searching for the word inside other words

**The code.** A regular expression that matches any of the ten words in the lower-cased text looks like the obvious search."""),
         code("""pattern = re.compile("|".join(sorted(T.WORDS, key=len, reverse=True)))   # war|wars|military|...
item["substring_hits"] = item.text.apply(lambda t: len(pattern.findall(t.lower())))
print("Hits:", item.substring_hits.sum())
print("Mean per 1,000 words:", round((1000 * item.substring_hits / item.n_words).mean(), 2))"""),
         md(f"""**The result.** {n(sub['total_hits'])} hits, {sub['mean_per1000']:.2f} per 1,000 words. The number is large but not absurd, and a reader would believe it.

**The diagnosis.** Print the words that contain a match but are not on the list."""),
         code("""false_words = Counter(t for toks in item.tokens for t in toks if t not in T.WORDS and pattern.search(t))
T.check("False hits", sum(false_words.values()), LECTURE["substring_false_hits_total"])
T.check("Extra hits over the careful count", int(item.substring_hits.sum() - item.hits.sum()), LECTURE["substring_false_hits_total"])
false_words.most_common(12)"""),
         see(f"""{n(false_total)} false hits. "War" appears inside software ({TOP['software']}), warranty ({TOP['warranty']}), and forward ({TOP['forward']}), and "award", "hardware", and "Delaware" follow. Technology firms write "software" and "hardware" all the time, so the error is largest for them and inflates exactly the supply-chain group."""),
         md("""**The fix.** Match whole words only. Either compare clean tokens with the list, as the careful rule does, or add `\\b`, a word boundary, around the pattern."""),
         code("""bounded = re.compile(r"\\b(" + "|".join(T.WORDS) + r")\\b")
fixed = item.text.apply(lambda t: len(bounded.findall(t.lower())))
T.check("Hits with word boundaries", int(fixed.sum()), LECTURE["pipelines"]["careful"]["total_hits"])"""),

         # ----- Trap 2
         md("""## Trap 2. Counting the whole filing instead of Item 1A

**The code.** Skip the section step and run the careful rule on the whole cleaned filing. It is less work, and it seems to use more information. The cell runs it on Exxon Mobil's 2021 filing."""),
         code("""raw = gzip.open(DATA / "xom_2021_lm_cleaned.txt.gz", "rt", encoding="utf-8").read()
whole_tokens = careful_tokens(T.strip_header(raw))
xom = stats.query("firm_id == 'XOM' and year == 2021").iloc[0]
print("Whole filing:", count_hits(whole_tokens), "hits in", len(whole_tokens), "words")
T.check("Exxon Mobil whole-filing hits", count_hits(whole_tokens), int(xom.whole_filing_hits))"""),
         md(f"""The 60 whole filings are too large to bundle, so their counts were computed in advance with this same code, and the check above confirms the stored count for Exxon Mobil. The cell below reads the stored counts for all 60."""),
         code("""cmp = item[["firm_id", "year", "per_1000"]].merge(stats[["firm_id", "year", "whole_filing_hits", "whole_filing_per1000"]], on=["firm_id", "year"])
print("Whole-filing hits:", cmp.whole_filing_hits.sum())
print("Mean per 1,000 words:", round(cmp.whole_filing_per1000.mean(), 2))"""),
         md(f"""**The result.** {n(whole['total_hits'])} hits, more than twice as many, at {whole['mean_per1000']:.2f} per 1,000 words.

**The diagnosis.** More hits came with far more words. Compare the rates and the ranking of filings."""),
         code("""cut = 100 * (1 - cmp.whole_filing_per1000.mean() / cmp.per_1000.mean())
rho = cmp.whole_filing_per1000.rank().corr(cmp.per_1000.rank())
print(f"The rate falls by {cut:.0f} percent")
T.check("Rank correlation with the careful measure", rho, LECTURE["pipelines"]["whole_filing"]["spearman_with_careful"], 3)"""),
         see(f"""The rate falls by {pct_less(whole['mean_per1000'], careful['mean_per1000'])} percent, and the rank correlation with the careful measure is only {whole['spearman_with_careful']:.2f}. Item 1A is under a tenth of a filing (Notebook 1), and the share differs across firms, so the whole-filing rate mostly measures how long the accounts and the attached documents are. The ranking of firms, which is what a regression uses, changes."""),
         md("""**The fix.** Cut out Item 1A first with `T.extract_item1a_section()`, as in Notebook 2. Then check that every filing has a section of a sensible length."""),
         code("""section = T.extract_item1a_section(raw)
T.check("Exxon Mobil Item 1A hits", count_hits(careful_tokens(section)), int(xom.careful_hits))"""),

         # ----- Trap 3
         md("""## Trap 3. Keeping punctuation

**The code.** Lower-case the text and split it at spaces. This is the first thing most people try."""),
         code("""item["punct_hits"] = item.text.apply(lambda t: count_hits(t.lower().split()))
print("Hits:", item.punct_hits.sum())
print("Mean per 1,000 words:", round((1000 * item.punct_hits / item.n_words).mean(), 2))"""),
         md(f"""**The result.** {n(punct['total_hits'])} hits, {punct['mean_per1000']:.2f} per 1,000 words. It looks like a slightly conservative count.

**The diagnosis.** List the tokens that contain a list word but carry punctuation."""),
         code("""missed = Counter(t for txt in item.text for t in txt.lower().split()
                 if t not in T.WORDS and PUNCT.sub("", t) in T.WORDS)
print(f"Hits lost: {100 * (1 - item.punct_hits.sum() / item.hits.sum()):.0f} percent")
missed.most_common(10)"""),
         see(f"""The count loses {pct_less(punct['total_hits'], careful['total_hits'])} percent of the hits. "sanctions,", "terrorism,", and "war," are not equal to "sanctions", "terrorism", and "war", so every term at the end of a clause or a sentence is missed. Long lists of risks, which are the point of Item 1A, end in commas."""),
         md("""**The fix.** Remove punctuation before splitting, as the careful rule does."""),
         code("""T.check("Hits after removing punctuation", int(item.text.apply(lambda t: count_hits(careful_tokens(t))).sum()), LECTURE["pipelines"]["careful"]["total_hits"])"""),

         # ----- Trap 4
         md("""## Trap 4. Keeping capital letters

**The code.** Remove punctuation but forget to lower the case."""),
         code("""item["case_hits"] = item.text.apply(lambda t: count_hits(PUNCT.sub(" ", t).split()))
print("Hits:", item.case_hits.sum())
T.check("Hits with case kept", int(item.case_hits.sum()), LECTURE["pipelines"]["no_lowercase"]["total_hits"])"""),
         md(f"""**The result.** {n(nocase['total_hits'])} hits, {nocase['mean_per1000']:.2f} per 1,000 words, close to the careful count.

**The diagnosis.** The missing words are those with a capital letter."""),
         code("""Counter(t for txt in item.text for t in PUNCT.sub(" ", txt).split() if t not in T.WORDS and t.lower() in T.WORDS)"""),
         see(f"""{careful['total_hits'] - nocase['total_hits']} hits lost, words such as "Terrorist", "Geopolitical", and "Military" at the start of a sentence or in a heading. The loss is small here, but it is not random. Firms that write risk headings in title case lose more hits, so the error can differ across firms."""),
         md("""**The fix.** Lower the case first."""),

         # ----- Trap 5
         md("""## Trap 5. Counting HTML tags as words

**The code.** Run the careful rule on the raw HTML, skipping the conversion to text. The excerpt is the opening of Exxon Mobil's Risk Factors from Notebook 1."""),
         code("""raw_html = (DATA / "xom_2021_item1a_raw.html").read_text(encoding="utf-8")
html_tokens = careful_tokens(raw_html)
print("Words:", len(html_tokens), " Hits:", count_hits(html_tokens), " Per 1,000 words:", round(1000 * count_hits(html_tokens) / len(html_tokens), 2))"""),
         md("""**The result.** A rate that looks like a low but possible number.

**The diagnosis.** Look at the most common "words"."""),
         code("""import html as htmllib
text_tokens = careful_tokens(htmllib.unescape(re.sub(r"<[^>]+>", " ", raw_html)))
print("Words after removing tags:", len(text_tokens), " Hits:", count_hits(text_tokens), " Per 1,000 words:", round(1000 * count_hits(text_tokens) / len(text_tokens), 2))
print(f"Tags inflate the word count {len(html_tokens) / len(text_tokens):.1f} times")
Counter(html_tokens).most_common(12)"""),
         see(f"""Among the commonest "words" are `font`, `span`, `style`, `div`, and `color`, which are formatting code. The hits are the same, while the word count rises, so the rate falls. This excerpt is mostly prose. Across whole raw filings, HTML code is {C['median_html_share_of_gross_pct']} percent of the median file, so the damage there is far larger. Filings formatted with more tags look less risky, which ties the measure to the software that produced the HTML."""),
         md("""**The fix.** Convert HTML to text first, as in Notebook 2, and check by printing part of the converted text."""),

         # ----- Trap 6
         md("""## Trap 6. Dividing by the wrong word count

**The code.** A summary file gives each filing's total word count. Merging it in and dividing the Item 1A hits by it looks efficient. Here the column `full_words` plays that role."""),
         code("""wrong = stats[["firm_id", "year", "full_words"]].merge(item[["firm_id", "year", "hits", "per_1000"]], on=["firm_id", "year"])
wrong["wrong_per_1000"] = 1000 * wrong.hits / wrong.full_words
print("Mean per 1,000 words:", round(wrong.wrong_per_1000.mean(), 3))"""),
         md("""**The result.** A small rate, which could pass for a measure of rare words.

**The diagnosis.** The numerator counts one section and the denominator counts the whole filing. Compare with the correct rate and its ranking."""),
         code("""print("Correct mean per 1,000 words:", round(wrong.per_1000.mean(), 3))
print(f"The wrong rate is {wrong.per_1000.mean() / wrong.wrong_per_1000.mean():.0f} times too small")
print("Rank correlation with the correct rate:", round(wrong.wrong_per_1000.rank().corr(wrong.per_1000.rank()), 2))"""),
         see("""The rate is many times too small, roughly one over Item 1A's share of the filing, and the ranking moves, because firms with long accounts look less risky. The numerator and the denominator must come from the same text."""),
         md("""**The fix.** Count the words of the text you searched, as the careful rule does with `n_words`. When a word count comes from another file, check it against your own count on a few filings."""),

         # ----- Trap 7
         md("""## Trap 7. Subtracting rows that belong to different firms

**The code.** To get each firm's change, take the 2023 rows and the 2021 rows and subtract one list from the other. The data are sorted by filing date, as data often are."""),
         code("""by_date = item.merge(pd.read_csv(DATA / "firms.csv")[["firm_id", "filing_date_2021", "filing_date_2023"]], on="firm_id")
by_date["filing_date"] = by_date.filing_date_2021.where(by_date.year == 2021, by_date.filing_date_2023)
by_date = by_date.sort_values(["year", "filing_date"])

after = by_date[by_date.year == 2023]
before = by_date[by_date.year == 2021]
change = after.per_1000.values - before.per_1000.values        # subtracts row 1 from row 1, row 2 from row 2, ...
print("Mean change:", round(change.mean(), 3))
print("Firms rising:", (change > 0).sum())
print(pd.Series(change, index=after.group.values).groupby(level=0).mean().round(3))"""),
         md(f"""**The result.** The mean change is exactly right, {careful['mean_rise_2021_2023']:.3f}, so a quick check against a known average passes.

**The diagnosis.** The mean of differences equals the difference of means whatever the order of the rows, so the mean cannot catch this error. Look at which firms were paired."""),
         code("""pairs = pd.DataFrame({"2023 firm": after.firm_id.values, "2021 firm": before.firm_id.values})
print((pairs["2023 firm"] != pairs["2021 firm"]).sum(), "of 30 pairs subtract two different firms")
pairs.head()"""),
         see(f"""Most pairs subtract one firm's 2021 rate from another firm's 2023 rate, because firms file on different dates in each year. The number of firms rising and the group means are wrong, while the overall mean is right. The wrong pairs even put the direct-exposure group first, the answer most people predicted, so this error would confirm a hypothesis that the data reject. The correct values are {careful['firms_rising']} firms rising and a supply-chain rise of {careful['group_rise']['supply']:.3f}."""),
         md("""**The fix.** Match on the firm identifier, never on row position. A pivot table does this."""),
         code("""w = item.pivot(index="firm_id", columns="year", values="per_1000")
w["change"] = w[2023] - w[2021]
T.check("Firms rising", int((w.change > 0).sum()), LECTURE["pipelines"]["careful"]["firms_rising"])
grp = item.drop_duplicates("firm_id").set_index("firm_id").group
T.check("Supply-chain rise", w.change.groupby(grp).mean()["supply"], LECTURE["pipelines"]["careful"]["group_rise"]["supply"], 3)"""),

         # ----- Trap 8
         md("""## Trap 8. Accuracy when one answer is rare

**The code.** Judge a classifier by its accuracy, the share of paragraphs it gets right. Here the model labels are the answer key, every paragraph the model did not label counts as "no", and two rules compete. Rule A says "yes" when a paragraph contains a word from the ten-word list. Rule B says "no" to every paragraph."""),
         code("""rows = []
for _, r in item.iterrows():
    for i, p in enumerate(T.split_paragraphs(r.text), start=1):
        rows.append({"para_id": f"{r.firm_id}_{r.year}_{i:03d}", "hits": count_hits(careful_tokens(p))})
paras = pd.DataFrame(rows).merge(pd.read_csv(DATA / "llm_labels.csv", keep_default_na=False)[["para_id", "geo_risk"]], on="para_id", how="left")
truth = paras.geo_risk == "yes"
rule_a = paras.hits > 0
rule_b = pd.Series(False, index=paras.index)
print(f"{truth.sum()} of {len(paras)} paragraphs are geopolitical, {100 * truth.mean():.1f} percent")
print(f"Rule A, the word list, accuracy {100 * (rule_a == truth).mean():.1f} percent")
print(f"Rule B, always no,     accuracy {100 * (rule_b == truth).mean():.1f} percent")"""),
         md("""**The result.** Rule B, which never finds anything, scores almost as high as the word list.

**The diagnosis.** When only a few percent of paragraphs are geopolitical, saying "no" is right most of the time. Precision and recall look at the "yes" answers only. Precision is the share of a rule's "yes" answers that are right, and recall is the share of true "yes" paragraphs that the rule finds."""),
         code("""for name, rule in [("Rule A, word list", rule_a), ("Rule B, always no", rule_b)]:
    tp = int((rule & truth).sum())
    precision = tp / rule.sum() if rule.sum() else float("nan")
    recall = tp / truth.sum()
    print(f"{name:<18}  precision {precision:.2f}  recall {recall:.2f}")"""),
         see("""Rule B has a recall of 0, because it finds no geopolitical paragraph at all. The word list finds part of them, and its precision shows how many of its finds are right. Report precision and recall, or a confusion table, whenever one class is rare."""),
         md("""**The fix.** Never report accuracy alone for a rare class. Report the confusion table, precision, and recall, and say what the answer key is. Here the key is itself a model, so these numbers measure agreement with the model, not truth."""),

         # ----- Recap
         md("""## Recap. The lecture's table, computed here

The cell below gathers the five cleaning choices of the lecture. Each row is computed in this notebook, except the whole-filing row, which is read from the stored counts checked in Trap 2."""),
         code("""table = pd.DataFrame({
    "Careful": [item.hits.sum(), item.per_1000.mean()],
    "Whole filing": [stats.whole_filing_hits.sum(), stats.whole_filing_per1000.mean()],
    "Case kept": [item.case_hits.sum(), (1000 * item.case_hits / item.n_words).mean()],
    "Punctuation kept": [item.punct_hits.sum(), (1000 * item.punct_hits / item.n_words).mean()],
    "Substring": [item.substring_hits.sum(), (1000 * item.substring_hits / item.n_words).mean()],
}, index=["Hits", "Rate per 1,000 words"]).T
keys = {"Careful": "careful", "Whole filing": "whole_filing", "Case kept": "no_lowercase",
        "Punctuation kept": "punctuation_kept", "Substring": "substring_match"}
for row, key in keys.items():
    T.check(f"{row}, hits", int(table.loc[row, "Hits"]), LECTURE["pipelines"][key]["total_hits"])
    T.check(f"{row}, rate", table.loc[row, "Rate per 1,000 words"], LECTURE["pipelines"][key]["mean_per1000"], 3)
table.round({"Hits": 0, "Rate per 1,000 words": 2})"""),
         see(f"""Ten OK lines and the table from the slide. The careful count is {n(careful['total_hits'])} hits, while the other four choices give between {n(punct['total_hits'])} and {n(sub['total_hits'])} on the same 60 sections. Every choice ran without an error."""),

         md("""## What you learned

1. Code that runs is not code that measures. Each trap above ran cleanly and gave a believable number.
2. Every trap was caught by looking at the data, by printing the matched words, the tokens, the most common "words", or the pairs of rows.
3. Check a result against a second route to the same number, and check the parts, not only the total. Trap 7 passed a check on the mean and failed on everything else.

This is the end of the workshop notebooks."""),
         ]
    write("07_looks_right_but_wrong.ipynb", c)


if __name__ == "__main__":
    primer()
    raw()
    cleaning()
    tokenization()
    wordlist()
    labels()
    validation()
    traps()
