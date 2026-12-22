# Improvement of "Monitoring AI Adoption in the U.S. Economy" (Allen, FEDS Notes, 3 April 2026)

The note reports that about 18 percent of US firms used AI at year-end 2025. The number is a 4-period moving average of
the Census Bureau's Business Trends and Outlook Survey (BTOS). The author published no code and no data, and does not
list the four survey periods behind the year-end point. This folder computes the number from the Census Bureau's public
workbooks. The full account is in [`../IMPROVEMENT-REPORT.md`](../IMPROVEMENT-REPORT.md).

## Result

- Ours: 17.500, the mean of 17.3, 17.2, 17.8 and 17.7 (periods 202524, 202525, 202526 and 202601). The note: 18. The
  point plotted in Figure 2 reads 17.45.
- The four periods follow from a check on 91 numbers of a later note by the same author and two others. The note's own
  Table 3 and the dates on the axis of its Figure 2 point to the same four.
- One plotted number misses: the retail marker of Figure 4 (ours 12.4, read 13.0). See section 4 of the report.

## How to run

    sh run_all.sh

Python 3 with pandas, numpy, openpyxl, scipy and Pillow, and curl. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4,
openpyxl 3.1.5. About a minute. The first step downloads the inputs. If a site refuses, download the files by hand from
the addresses in `inputs/SOURCES.tsv`, under the names given there.

## Files

- `code/fetch_inputs.py`: downloads the inputs and compares each with its recorded checksum.
- `code/btos_ai.py`: the main output, the check that fixes the four periods, and 22 checks. Writes `out/main.csv` and
  `out/checks.txt`.
- `code/read_figures.py`: reads the plotted points from the images of Figures 2, 3 and 4. Writes `out/figure_readings.csv`.
- `code/check_old_series.py`: compares those points, and the numbers of the text on the old question wording, with the
  agency's files. Writes `out/checks_old_series.txt` and `out/figure_comparison.csv`.
- `out/choices.tsv`: every choice the note does not settle.
- `out/main_col3_agency.csv` and `out/main_ref4_exclude.csv`: two diagnostic runs, never used for the match.
- `test/test_gate_stop.py`: the run must stop when no choice of periods passes the check. `test/RESULT.txt`: what was run.
- `inputs/SOURCES.tsv`: address, date and checksum of each input. The inputs themselves are not in the repository.

## Switches of btos_ai.py

- `--window auto | ref4 | col3`. `auto` keeps the choice of periods that reproduces the later note's figure file, and
  stops if none does. `ref4` dates an average by the end of its last reference period. `col3` dates it by the end of
  collection, which leaves only three periods with the new wording by 28 December 2025.
- `--dk agency | exclude`. The agency's published share, or Yes over Yes plus No.

## Layout of the Census workbooks

The sheet "Response Estimates" has question ID, question, answer ID, answer and one column per two-week period (YYYYPP).
Values are text such as "17.3%" ("S" is suppressed). The size and sector workbooks add a first column with the group.
