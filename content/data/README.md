# The workshop data

Every file here is small enough to run in a browser. Together the files take about 4.8 MB. They are plain text, because the browser version cannot read compressed files.

| File | Contents | Source |
|---|---|---|
| `firms.csv` | The 30 firms, with name, SEC identifier (CIK), group, industry code, filing dates, and links to EDGAR | SEC EDGAR |
| `item1a.csv` | The Risk Factors section (Item 1A) of the 60 filings, one row per filing | Loughran and McDonald cleaned 10-K files, from public SEC filings |
| `xom_2021_lm_cleaned.txt` | One complete cleaned filing, Exxon Mobil's 10-K filed on 24 February 2021 | Loughran and McDonald cleaned 10-K files |
| `xom_2021_item1a_raw.html` | The opening of that filing's Risk Factors section as raw HTML, exactly as EDGAR serves it | SEC EDGAR |
| `xom_2021_item1a_raw.json` | The address, size, and position of that excerpt in the original document | SEC EDGAR |
| `filing_stats.csv` | For each filing, the file sizes, word counts, token counts, and the hit counts of every cleaning choice | Computed by the instructor script `cleaning_demo.py` |
| `cleaning_demo.json` | The summary of `filing_stats.csv`, the numbers shown on the lecture slides | Computed by `cleaning_demo.py` |
| `practical_summary.json` | The stored results of the model-label measure and the label checks | Computed by the instructor script `analyze.py` |
| `llm_labels.csv` | The model's label, category, and evidence quote for 1,242 paragraphs | Claude Sonnet 5.5, run on 8 November 2026 |
| `llm_labels_second.csv` | A second, separate run of the same model on 100 of those paragraphs | Claude Sonnet 5.5 |
| `hand_label_set.csv` | The ten paragraphs that students label by hand | Drawn from `item1a.csv` |
| `prompt.txt` | The fixed instructions the model received | Workshop |
| `bert_vocab.txt` | The 30,522-entry vocabulary of the bert-base-uncased model | Google's BERT release, Apache License 2.0 |

## Credits and terms

The 10-K text is from filings that firms make public through the SEC's EDGAR system. The cleaned versions come from the Software Repository for Accounting and Finance of Tim Loughran and Bill McDonald at the University of Notre Dame (https://sraf.nd.edu/sec-edgar-data/cleaned-10x-files/, accessed 7 December 2026). That site provides its data for non-commercial purposes. The files here are for teaching only and should not be used commercially.

The firms were ranked by total assets in Compustat, and no Compustat data are included. The BERT vocabulary is distributed under the Apache License 2.0 (https://github.com/google-research/bert, accessed 7 December 2026).

The language-model labels were made once, in advance, because a browser cannot run a large language model. A new run of the same model can give different labels.
