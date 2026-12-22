"""Compare the BTOS numbers the note prints or plots beside its main output with the agency's public files.

Run after btos_ai.py and read_figures.py:
  python3 -I code/check_old_series.py [--inputs inputs] [--out out]

It adds what btos_ai.py does not cover: the whole left panel of Figure 2 (the main output is its last point), the
left panels of Figures 3 and 4, and the numbers of the text on the old series and on the jump between the wordings.
The old series comes from the agency's own table "AI Core Questions.xlsx".

Rule for a printed number: equal at the printed rounding, or within 4 percent. Rule for a plotted number: within 4
percent, or within one and a half pixels of the figure. Misses are listed; nothing is tuned.
Output: out/checks_old_series.txt and out/figure_comparison.csv.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from btos_ai import load_question, ma, pct  # noqa: E402

WINDOW = ["202524", "202525", "202526", "202601"]     # chosen by the gate in btos_ai.py
PIXEL = {2: 20 / 257, 3: 28 / 270, 4: 32 / 274}       # points per pixel, from the axis ticks


def old_series(path, sheet, qid, group_col):
    """Old wording, answer Yes: table period x group (one column "US" for the nation)."""
    d = pd.read_excel(path, sheet_name=sheet, header=None, dtype=object)
    o = 1 if group_col else 0
    hdr = [str(x).split(".")[0] for x in d.iloc[0]]
    b = d.iloc[1:]
    b = b[(pd.to_numeric(b[o], errors="coerce") == qid) & (b[o + 3].astype(str).str.strip() == "Yes")]
    names = b[0].astype(str).tolist() if group_col else ["US"]
    if len(b) != len(names) or len(set(names)) != len(names) or not len(b):
        sys.exit(f"STOP: question {qid} not found once per group in {sheet}")
    t = pd.DataFrame({g: [pct(v) for v in b.iloc[i, o + 4:]] for i, g in enumerate(names)}, index=hdr[o + 4:])
    return t.sort_index()


def half_up(x, nd=0):
    return np.floor(x * 10 ** nd + 0.5 + 1e-9) / 10 ** nd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", default="inputs")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    new, old = os.path.join(a.inputs, "census-2026-12-18"), os.path.join(a.inputs, "census-2026-12-22", "AI Core Questions.xlsx")
    use = old_series(old, "National Estimates", 7, False)
    plan = old_series(old, "National Estimates", 24, False)
    size = old_series(old, "Employment Size Estimates", 7, True)
    sec = old_series(old, "Sector Estimates", 7, True)
    roll = lambda t: t.rolling(4).mean()      # a period with a suppressed value gives no average
    m_use, m_plan, m_size, m_sec = roll(use)["US"], roll(plan)["US"], roll(size), roll(sec)
    fig_old = {(2, "adopted"): m_use, (2, "planned"): m_plan, (3, "1-49"): m_size[list("ABCD")].mean(axis=1),
               (3, "50-99"): m_size["E"], (3, "100-249"): m_size["F"], (3, "250+"): m_size["G"]}
    fig_old.update({(4, s): m_sec[s] for s in ("54", "52", "62", "31", "44")})

    nat = os.path.join(new, "National.xlsx")
    nsize = load_question(os.path.join(new, "Employment Size Class.xlsx"), 7, "Yes", group_col=True)
    nsec = load_question(os.path.join(new, "Sector.xlsx"), 7, "Yes", group_col=True)
    grp = lambda t, g: ma(t[t.group == g], WINDOW)
    fig_new = {(2, "adopted"): ma(load_question(nat, 7, "Yes"), WINDOW), (2, "planned"): ma(load_question(nat, 28, "Yes"), WINDOW),
               (3, "1-49"): np.mean([grp(nsize, g) for g in "ABCD"]), (3, "50-99"): grp(nsize, "E"),
               (3, "100-249"): grp(nsize, "F"), (3, "250+"): grp(nsize, "G")}
    fig_new.update({(4, s): grp(nsec, s) for s in ("54", "52", "62", "31", "44")})

    lines = []

    def say(s):
        print(s)
        lines.append(s)

    # ---- plotted numbers ----
    r = pd.read_csv(os.path.join(a.out, "figure_readings.csv"), dtype={"series": str})
    periods = list(use.index)[3:]                        # 51 averages, 202322 to 202520
    if len(periods) != 51:
        sys.exit("STOP: the old series does not have 51 four-period averages")
    r["period"] = ["+".join((WINDOW[0], WINDOW[-1])) if w == "new" else periods[int(k)] for w, k in zip(r.wording, r.point.fillna(0))]
    r["ours"] = [fig_new[(f, s)] if w == "new" else fig_old[(f, s)][p]
                 for f, s, w, p in zip(r.figure, r.series, r.wording, r.period)]
    r["gap"] = r.ours - r.reading
    r["pixels"] = r.gap / r.figure.map(PIXEL)
    r["verdict"] = np.where((r.gap.abs() <= 0.04 * r.reading) | (r.pixels.abs() <= 1.5), "PASS", "MISS")
    r.loc[r.ours.isna(), "verdict"] = "NO AGENCY VALUE"
    r.round(3).to_csv(os.path.join(a.out, "figure_comparison.csv"), index=False)
    say("PLOTTED NUMBERS, left panels (ours against the reading of the image; new wording = one marker, old = the line)")
    for (f, s, w), g in r.groupby(["figure", "series", "wording"], sort=True):
        n = 1 if w == "new" else 51
        c = g.verdict.value_counts().to_dict()
        say(f"- Figure {f}, {s}, {w} wording: {len(g)} of {n} readable; {c}; "
            + (f"ours {g.ours.iloc[0]:.3f}, read {g.reading.iloc[0]:.2f}" if w == "new"
               else f"mean gap {g.gap.mean():+.3f}, largest {g.gap.abs().max():.3f} ({g.pixels.abs().max():.1f} pixels)"))

    # ---- printed numbers ----
    say("")
    say("PRINTED NUMBERS (ours | the note | equal at the printed rounding | within 4 percent | verdict)")

    def printed(name, ours, paper, nd=0):
        eq, near = abs(half_up(ours, nd) - paper) < 1e-6, abs(ours - paper) <= 0.04 * abs(paper)
        say(f"- {name}: {ours:.3f} | {paper} | {'yes' if eq else 'no'} | {'yes' if near else 'no'} | {'PASS' if eq or near else 'MISS'}")

    end, year = "202520", "202420"
    growth = lambda t: (100 * (t[end] / t[year] - 1), t[end] - t[year])
    g, p = growth(m_use)
    printed("Old series, growth in the year to September 2025, percent (abstract; text on Figure 2)", g, 68)
    printed("Old series, the same in points (text on Figure 2)", p, 3.9, 1)
    printed("Planned use at the beginning of 2025, percent (text on Figure 2: around 9; average ending 202501)", m_plan["202501"], 9)
    printed("Old series, last point of use (accessible page: about 10)", m_use[end], 10)
    printed("Old series, last point of planned use (accessible page: about 14)", m_plan[end], 14)
    printed("Old series, rise of use, first to last point (accessible page: about 6)", m_use[end] - m_use[periods[0]], 6)
    printed("Old series, rise of planned use, first to last point (accessible page: about 7)", m_plan[end] - m_plan[periods[0]], 7)
    five = {"54": "professional services", "52": "finance", "62": "health care", "31": "manufacturing", "44": "retail"}
    jump = {s: (100 * (fig_new[(4, s)] / m_sec[s][end] - 1), fig_new[(4, s)] - m_sec[s][end]) for s in five}
    printed("Jump between wordings, professional services, percent (text on Figure 4)", jump["54"][0], 47)
    printed("Jump between wordings, professional services, points (text on Figure 4)", jump["54"][1], 10.6, 1)
    printed("Jump between wordings, manufacturing, percent (text on Figure 4)", jump["31"][0], 159)
    printed("Jump between wordings, manufacturing, points (text on Figure 4)", jump["31"][1], 7.5, 1)
    gr = {s: growth(m_sec[s]) for s in five}
    printed("Finance, growth in the year to September 2025, percent (text on Figure 4)", gr["52"][0], 127)
    printed("Finance, the same in points (text on Figure 4)", gr["52"][1], 9.3, 1)
    printed("Median growth of the five industries (text on Figure 4)", float(np.median([v[0] for v in gr.values()])), 76)
    lo, hi = min(jump, key=lambda s: jump[s][0]), max(jump, key=lambda s: jump[s][0])
    say(f"- Smallest and largest jump in percent: {five[lo]} and {five[hi]} | professional services and manufacturing | "
        + ("PASS" if (lo, hi) == ("54", "31") else "MISS"))
    say("  jumps, percent: " + ", ".join(f"{five[s]} {v[0]:.1f}" for s, v in jump.items())
        + "; growth, percent: " + ", ".join(f"{five[s]} {v[0]:.1f}" for s, v in gr.items()))

    eig = pd.read_excel(os.path.join(a.inputs, "eig-copies", "National-20251208.xlsx"), sheet_name="Response Estimates",
                        header=None, dtype=object)
    eig = eig[(pd.to_numeric(eig[0], errors="coerce") == 7) & eig[1].astype(str).str.contains("producing goods")
              & (eig[3].astype(str).str.strip() == "Yes")].iloc[0, 4:].tolist()
    eig = [pct(v) for v in eig]
    ag = use["US"].sort_index(ascending=False).tolist()
    say(f"- Third-party copy of December 2025 against the agency's table, old series, use: "
        f"{sum(x == y for x, y in zip(eig[-len(ag):], ag))} of {len(ag)} periods equal")

    # ---- how the note labels its averages (evidence on the window from the note itself) ----
    say("")
    d = pd.read_excel(old, sheet_name="Collection and Reference Dates", header=0, dtype=object)
    d.index = d.iloc[:, 0].astype(str).str.split(".").str[0]
    printed_ticks = ["10/23", "01/24", "05/24", "08/24", "11/24", "02/25", "06/25", "09/25"]
    tick_p = [periods[7 * i] for i in range(8)]
    dates = pd.read_excel(nat, sheet_name="Collection and Reference Dates", header=None, dtype=object)
    dates = dates[dates[3].astype(str).str.match(r"20\d{4}")]
    for col, j in (("Ref End", 7), ("Col Start", 4), ("Col End", 5)):
        lab = [pd.to_datetime(d.loc[q, col]).strftime("%m/%y") for q in tick_p]
        say(f"Date labels of the old series in Figure 2 if an average is dated by its last period's {col}: {' '.join(lab)}"
            f" -> {sum(x == y for x, y in zip(lab, printed_ticks))} of 8 equal to the note's ({' '.join(printed_ticks)})")
        dec = dates[pd.to_datetime(dates[j], errors="coerce").dt.strftime("%m/%y") == "12/25"][3].astype(str).max()
        say(f"  and the last period dated 12/25 is then {dec}")
    with open(os.path.join(a.out, "checks_old_series.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
