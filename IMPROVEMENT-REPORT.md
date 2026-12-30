# Improvement report: Monitoring AI Adoption in the U.S. Economy

| | |
|---|---|
| Study | Monitoring AI Adoption in the U.S. Economy |
| Authors | Jeffrey S. Allen, 2026 |
| Version used | FEDS Notes, Board of Governors of the Federal Reserve System, 3 April 2026, https://doi.org/10.17016/2380-7172.4032 (a web page, without page numbers) |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 6 of 6: the main number is computed from the Census Bureau's public files and matches; marked "our code; survey files of December 2026" |
| Date | 18 December 2026 (search, code, checks); 22 December 2026 (second check, more checks, this report) |
| Done by | Claude Opus 5.5 (search, plan, code and checks) and Claude Opus 5.6 (second check, added checks, report), under the census project's improvement protocol |
| Cost | 8.77 dollars at API list prices: 6.77 for the search, plan, code and checks of 18 December and 2.00 for the second check and the added checks of 22 December |

## 1. Summary
The note takes its main number from a public Census Bureau survey, but it came with no code and no data, and it does not
list the four survey periods behind the number. This work adds code that computes it from the Census Bureau's public
files. It gives 17.5 percent of US firms using AI at year-end 2025, against the note's "about 18 percent" (Table 1 and
abstract), which moves the study from 2 to 6 of 6.

## 2. What the authors published
- **The note itself**, with four figures and a text version of the figures. It links to the Census Bureau's survey page.
  It has no link to code or to a data file of its own.
- **A later note** by the same author and two others ("The AI Buildout and the Economy", 17 July 2026) has a figure data
  file. One sheet holds the survey's AI use rate by firm size, as a 4-period moving average. It has no series for all
  firms, so it does not contain the main number. It is used here only as a check.
- Places searched on 18 December 2026: GitHub, OSF, Harvard Dataverse and Zenodo, nothing by the author. The author's page
  lists the notes and no code or data. openICPSR answered with an error.

## 3. What was improved
All code is in `code/`.

- `btos_ai.py` reads the Census workbooks and takes the share of firms that answer yes to the AI question with the new
  wording ("in any of its business functions"). It finds which four survey periods the author averages, and computes the
  main number. If no choice of periods passes that check, it stops.
- `read_figures.py` reads the plotted points from the images of Figures 2, 3 and 4.
- `check_old_series.py` compares those points, and the numbers of the text on the old question wording, with the Census
  Bureau's files.
- `fetch_inputs.py` downloads the inputs and compares them with the recorded checksums.

## 4. How it was checked
The code of 18 December was run again on 22 December 2026 by a second agent, in a separate copy. Every output file was
identical. The Census workbooks were downloaded again that day and had not changed. The parts added on 22 December
(`read_figures.py`, `check_old_series.py`, `fetch_inputs.py`, and the stop and its test) were run again from a clean copy
when this repository was prepared, with the same inputs. Every output file was identical to the one in the working folder, and the
test passed.

- **Main number: matches.** The rule was set before the code was run: within 4 percent, equal at the printed rounding, and the four
  periods confirmed by the check below.

| AI use by US firms, year-end 2025, percent | Value |
|---|---|
| Printed (Table 1; "about 18 percent" in the abstract and the text) | 18 |
| Read from the marker in Figure 2 | 17.45 |
| Ours, mean of 17.3, 17.2, 17.8 and 17.7 | 17.500 |

- **A caution on the rounding.** 17.500 is exactly on the half. It gives 18 when halves round up. The match rests on the 4
  percent band and on the periods, not on the rounding alone.
- **Which four periods: settled by three separate checks.** They are 202524, 202525, 202526 and 202601, collected from 17
  November 2025 to 11 January 2026. The last one asks about 15 to 28 December.
  - The later note's figure file: this choice reproduces 91 of 91 numbers at two decimals. The other choice (three periods,
    dated by the end of collection) reproduces 1 of 91.
  - Table 3 of the note: the sample shares by firm size over these four periods are 89.6, 5.1, 3.2 and 2.2, as printed.
  - The date axis of the note's Figure 2: 8 of 8 dates fit this way of dating an average, against 4 of 8 for the other.
- **Printed numbers beside the main one: all match.** They include planned use (21.4 against 21), six sectors (footnote 6 and
  the text on Figure 4), the 68 percent growth of the old series (67.5), the jumps between the two wordings (46.6 against 47
  percent for professional services, 158.5 against 159 for manufacturing) and the growth in finance (126.6 against 127).
- **Plotted numbers, Figure 2, left panel: all match.** This covers both markers, and the 83 points of the two lines that can
  be read from the image out of 102. The largest gap is 0.08 points, about one pixel.
- **Plotted numbers, left panels of Figures 3 and 4: one miss.** All 282 readable points of the nine lines match, and 8 of 9
  markers.
  - The miss is the retail marker of Figure 4: ours 12.4, read 13.0.
  - The manufacturing marker passes the rule but sits lower than our value (ours 12.15, read 11.7). The other markers are
    within one pixel.
  - The text of the note fits our value for manufacturing: a jump of 7.5 points, or 159 percent.
  - The two markers would overlap at our values. In the figure they just touch. They may have been moved apart to be
    readable. That is a guess, and the note does not say so.
- **Two errors found and fixed on 22 December.** The code went on with a warning when no choice of periods passed the
  check, and it should stop. A test now covers it. The collection dates of one survey period were wrong in a comment and in
  the list of choices. No number changed.
- **The download step.** The Census and Federal Reserve sites refused a first version of `fetch_inputs.py` that used Python's own
  downloader, and they were not asked again. The script now calls curl. When this repository was prepared, it was run once into an
  empty folder. All 11 files came down, and each had the recorded checksum.

## 5. What it does not do
- It does not go behind the Census Bureau's published estimates. The firms' answers are confidential, and the note did not
  use them either.
- It does not compute the note's numbers from the two other surveys: 41 percent of workers, and 78 and 54 percent on an
  employment-weighted basis. The note takes those from other publishers.
- It does not cover Figure 1, the right panels of Figures 2 to 4, Table 2, or the other columns of Table 3.
- It does not say whether 18 percent is the right measure of AI use.
- Score: a 5 of 6 would apply if the agency's published estimates were counted as processed data. The code computes the number from
  those published estimates, and not from the firms' answers.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **The four periods.** See section 4. With the three periods of the other reading the number is 17.43.
- **Firms that answer "do not know".** They stay in the total, as in the Census Bureau's published share. Without them the
  number is 19.6.
- **Copy of the data.** The Census workbooks are those of December 2026. The author's own download is not public. For the
  first two of the four periods, copies saved in December 2025 give the same values. No earlier copy was at hand for the other two.

## 7. How to get the data
All inputs are public and need no sign-in. The addresses and checksums are in `inputs/SOURCES.tsv`. This repository holds
no data.

- Census Bureau, https://www.census.gov/hfp/btos/data_downloads: `National.xlsx`, `Employment Size Class.xlsx`,
  `Sector.xlsx`, `URR.xlsx` (response counts) and `AI Core Questions.xlsx` (the old wording). New periods are added
  every two weeks.
- Federal Reserve Board: the figure data of the later note, and the images of Figures 2, 3 and 4.
- Two copies of the Census national workbook saved in December 2025 by the Economic Innovation Group, on GitHub
  (EIG-Research/ai-btos). They serve two checks and not the main number.

## 8. How to run it
From the folder `improved/`.

Python 3 with pandas, numpy, openpyxl, scipy and Pillow, and curl. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4 and
openpyxl 3.1.5.

```
sh run_all.sh
```

It downloads the inputs, computes the main number, runs the checks and the test, and takes about a minute.

## 9. Files
- `improved/README.md`: how to run, the files, the switches of `btos_ai.py`.
- `improved/run_all.sh`: downloads the inputs, runs the chain, the checks and the test.
- `improved/code/`: `btos_ai.py`, `read_figures.py`, `check_old_series.py`, `fetch_inputs.py`.
- `improved/out/`: `main.csv` (the main number), `main_col3_agency.csv` and `main_ref4_exclude.csv` (two diagnostic runs), `checks.txt`,
  `checks_old_series.txt`, `choices.tsv`, and `figure_readings.csv` and `figure_comparison.csv` (points measured on the images of
  the note's figures, and their comparison with our values).
- `improved/test/`: `test_gate_stop.py` and `RESULT.txt`, the record of what was run.
- `improved/inputs/SOURCES.tsv`: the list of files to download, with addresses and checksums.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
