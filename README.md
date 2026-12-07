# Textual analysis of 10-K filings, a hands-on workshop

These notebooks teach textual analysis of annual reports step by step. Students open one 10-K, clean it, split it into tokens, build a word-list measure of geopolitical risk, read language-model labels, and test whether the measures are valid. The last notebook shows eight pieces of code that run without an error, give a believable number, and are wrong.

The sample is the Risk Factors section (Item 1A) of 60 10-K filings from 30 large US firms, ten in each of three industry groups. Each firm has one filing from 2021 and one from 2023, before and after Russia's invasion of Ukraine on 24 February 2022. Every number in the notebooks is computed from the bundled text and checked against the results shown in the lecture.

## Open it in your browser

**[Open the workshop in your browser](https://harrisvu.github.io/llm-finance-10k-workshop/lab/index.html?path=01_raw_10k.ipynb)**

The browser version needs no installation and no account. Python runs inside the browser through JupyterLite. The first cell takes up to a minute while the browser downloads Python and pandas, and later cells run quickly. Use a recent Chrome, Edge, Firefox, or Safari window. Private or incognito windows also work, although they forget your changes when you close them.

Your changes are saved in your own browser, not on the website. To start a notebook again from the original, right-click it in the file list, choose Delete, and reload the page.

## Run it on your own computer

You need Python 3.10 or later. In a terminal, run these lines one at a time.

```
git clone https://github.com/HarrisVu/llm-finance-10k-workshop.git
cd llm-finance-10k-workshop
python -m pip install -r requirements.txt
jupyter lab content
```

JupyterLab opens in your browser with the notebooks in the left panel. Without git, click the green Code button on the GitHub page, choose Download ZIP, unzip the folder, and run the last two lines inside it. The notebooks give the same results on your computer as in the browser.

## The notebooks

| Notebook | What it covers | Time |
|---|---|---|
| `00_python_primer.ipynb` | Python for complete beginners, with exercises and answers. Do it before the workshop | 25 minutes |
| `01_raw_10k.ipynb` | Opening a 10-K and measuring how little of the raw file is text | 8 minutes |
| `02_cleaning.ipynb` | Turning HTML into text, cutting out Item 1A, finding leftovers, and the careful cleaning rule | 8 minutes |
| `03_tokenization.ipynb` | Words for a word list against sub-word tokens for a language model, and the 512-token limit | 5 minutes |
| `04_word_list_measure.ipynb` | A ten-word measure of geopolitical risk, words in context, and a test of a written prediction | 8 minutes |
| `05_model_labels.ipynb` | Language-model labels made in advance, checks on their evidence, and their stability | 10 minutes |
| `06_validation.ipynb` | Labelling paragraphs by hand, the precision of each word, what the filter misses, and rank agreement | 12 minutes |
| `07_looks_right_but_wrong.ipynb` | Eight traps, each with the wrong code, its result, the diagnosis, and the fix | 15 minutes |

Each step has a short explanation, code that runs, and a note on what you should see. Lines that start with `OK` confirm that your result equals the stored one. A cell that stops with an error naming a check means the data or the code has changed.

## The workshop on 10 December 2026, 11:15 to 11:50

The 35 minutes cover the core of each notebook. The rest is for home.

| Minutes | Notebook and steps | What students do |
|---|---|---|
| 0 to 3 | Open the browser link, run the setup cell of `01` | See "Setup OK" while Python loads |
| 3 to 8 | `01`, Steps 1 to 6 | Find that the median raw filing is under 2 percent text and that Item 1A is under a tenth of the report |
| 8 to 13 | `02`, Steps 1 to 6 | Convert HTML, cut out Item 1A, and reproduce the careful count of the lecture |
| 13 to 16 | `03`, Steps 3 to 6 | See "geopolitical" split into three tokens, and why a section needs many 512-token pieces |
| 16 to 21 | `04`, Steps 1, 2, 5, and 6 | Write a prediction, build the measure, and see the supply-chain group rise most |
| 21 to 31 | `07`, Traps 1 to 5, then Trap 7 | Run each wrong version, find why it is wrong, and reproduce the lecture's table |
| 31 to 35 | `06`, Step 2 for three paragraphs, then the take-home points | Label paragraphs by hand and compare with the model |

At home, students do `00` before the day if they are new to Python, and `05`, the rest of `06`, and Traps 6 and 8 of `07` afterwards.

## How the browser version works

The site is built with JupyterLite and its Pyodide kernel, which run Python in the browser. GitHub Actions builds the site from the `content` folder on every push and publishes it on GitHub Pages, as set in `.github/workflows/deploy.yml`. The browser cannot download filings from SEC EDGAR or run a large language model, so the text and the model labels are bundled in `content/data`. The file `content/data/README.md` lists every data file, its source, and its terms.

## For the instructor

The `instructor` folder rebuilds and tests everything. It needs the original workshop kit and the local copy of the cleaned filings, so students cannot run it.

1. `python instructor/make_data.py` writes `content/data` and stops unless every count matches the lecture's results filing by filing.
2. `python instructor/make_notebooks.py` writes the notebooks. Every number in their text is filled in from the stored results.
3. `python instructor/run_all.py` runs every notebook from top to bottom and stops at the first error.
4. `jupyter lite build --contents content --output-dir dist`, after `pip install -r requirements-site.txt`, builds the website locally.

A browser that has opened a notebook keeps its own saved copy, and that copy hides any later update of the website. To see the new version, delete the notebook in the file list and reload the page. Data files must stay uncompressed, because the browser version reads a file such as `item1a.csv.gz` as text and corrupts it.

The data are for teaching. The Item 1A text of the 60 filings comes from the cleaned 10-X files that Tim Loughran and Bill McDonald publish in the Software Repository for Accounting and Finance (SRAF) at the University of Notre Dame. SRAF provides these files for non-commercial use only, so the text here should not be used commercially. The word list in the notebooks is a ten-word list for teaching, not a research measure.
