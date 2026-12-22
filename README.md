# Improvement of "Monitoring AI Adoption in the U.S. Economy" (Allen)

FEDS Notes, Board of Governors of the Federal Reserve System, 3 April 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code that computes the
note's main number (about 18 percent of US firms used AI at year-end 2025) from the Census Bureau's public survey files, with checks against
the numbers and figures the note prints. Everything is in `improved/`. It holds none of the author's materials and no input data.

## Where to get the original materials

- **The note**: https://doi.org/10.17016/2380-7172.4032 (a web page). The author published no code and no data for it. Section 2 of the
  report lists the places searched.
- **Census Bureau, Business Trends and Outlook Survey** (public): https://www.census.gov/hfp/btos/data_downloads. The files used are
  `National.xlsx`, `Employment Size Class.xlsx`, `Sector.xlsx`, `URR.xlsx` and `AI Core Questions.xlsx`.
- **Figure data of a later note** by the same author and two others (public): https://www.federalreserve.gov/econres/notes/feds-notes/feds-ai-buildout-figure-data.xlsx.
  It serves as a check.
- **Images of Figures 2, 3 and 4 of the note** (public), at the addresses in `improved/inputs/SOURCES.tsv`. The code reads plotted points from them.
- **Two copies of the Census national workbook** saved in December 2025 by the Economic Innovation Group (public), on GitHub, repository
  EIG-Research/ai-btos. They serve two checks.

All addresses, dates and checksums are in `improved/inputs/SOURCES.tsv`. No input needs a sign-in.

## Running

Python 3 with pandas, numpy, openpyxl, scipy and Pillow, and curl. From `improved/`:

    sh run_all.sh      # downloads the inputs, runs the chain, the checks and the test; about a minute

If a site refuses the download, get the files by hand from the addresses in `improved/inputs/SOURCES.tsv`, under the names given there.
