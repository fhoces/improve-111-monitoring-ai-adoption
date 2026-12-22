"""Rebuild the year-end 2025 firm AI use rate of Allen (2026), "Monitoring AI Adoption in the U.S. Economy",
FEDS Notes, from the Census Bureau's public BTOS workbooks, and check it against the note and a later note.

Run:  python3 -I code/btos_ai.py [--inputs inputs] [--out out] [--window auto|ref4|col3] [--dk agency|exclude]

Switches (see README.md and out/choices.tsv):
  --window  auto  = pick the window convention that reproduces the later note's Figure_8 (the gate), default
            ref4  = 4-period moving average ending at the period whose reference period ends on the date
            col3  = moving average ending at the period whose collection ends on the date (only 3 new-wording
                    periods exist by 2025-12-28: 202524 to 202526)
  --dk      agency  = the agency's published share (Yes over Yes + No + Do not know), default
            exclude = Yes over Yes + No (diagnostic only)
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

PHRASE = "in any of its business functions"
NEW_START = "202524"  # first period of the new wording (Census notice; the workbook has "." before it)


def pct(v):
    """Parse a Census cell such as '17.3%' to 17.3; '.', 'S' or blank give NaN."""
    if isinstance(v, (int, float)) and not pd.isna(v):
        return float(v) * (100.0 if abs(v) <= 1 else 1.0)
    s = str(v).strip()
    if s.endswith("%"):
        try:
            return float(s[:-1])
        except ValueError:
            return np.nan
    return np.nan


def load_question(path, qid, answer, group_col=False):
    """Return a long table (group, period, value) for one question ID and answer, new wording only.

    Selects by question ID and by the phrase "in any of its business functions" (ID 7 and ID 28 carried
    both wordings in December 2025). Fails if the selection is empty or ambiguous."""
    d = pd.read_excel(path, sheet_name="Response Estimates", header=None, dtype=object)
    off = 1 if group_col else 0
    hdr = list(d.iloc[0])
    body = d.iloc[1:]
    qcol, textcol, anscol = off, off + 1, off + 3
    sel = body[(pd.to_numeric(body[qcol], errors="coerce") == qid)
               & body[textcol].astype(str).str.contains(PHRASE, regex=False)
               & (body[anscol].astype(str).str.strip() == answer)]
    if sel.empty:
        sys.exit(f"STOP: no row for question {qid}, answer {answer}, new wording, in {path}")
    groups = sel[0].astype(str) if group_col else pd.Series(["US"] * len(sel), index=sel.index)
    if groups.duplicated().any():
        sys.exit(f"STOP: question {qid} answer {answer} selected more than once per group in {path}")
    rows = []
    for idx, r in sel.iterrows():
        for c in range(off + 4, len(hdr)):
            per = str(hdr[c]).split(".")[0]
            if per.isdigit():
                rows.append((groups[idx], per, pct(r[c])))
    out = pd.DataFrame(rows, columns=["group", "period", "value"])
    return out[out.period >= NEW_START].sort_values(["group", "period"]).reset_index(drop=True)


def load_dates(path):
    d = pd.read_excel(path, sheet_name="Collection and Reference Dates", header=None, dtype=object)
    hdr = [str(x).strip() for x in d.iloc[0]]
    i_p = hdr.index("Smpdt")
    out = pd.DataFrame({
        "period": d.iloc[1:, i_p].astype(str).str.split(".").str[0],
        "col_end": pd.to_datetime(d.iloc[1:, i_p + 2], errors="coerce"),
        "ref_end": pd.to_datetime(d.iloc[1:, i_p + 4], errors="coerce"),
    })
    return out[out.period.str.isdigit()].reset_index(drop=True)


def window_periods(dates, date, convention, n=4):
    """Periods of the moving average labelled `date` under a convention, new wording only."""
    key = "ref_end" if convention == "ref4" else "col_end"
    hit = dates[dates[key] == pd.Timestamp(date)]
    if len(hit) != 1:
        return []
    allp = sorted(dates.period)
    end = hit.period.iloc[0]
    k = allp.index(end)
    return [p for p in allp[max(0, k - n + 1): k + 1] if p >= NEW_START]


def ma(series, periods):
    """Plain mean of the values of `periods` (NaN if any is missing)."""
    v = series.set_index("period").reindex(periods)["value"]
    return float(v.mean()) if len(v) and v.notna().all() else np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", default="inputs")
    ap.add_argument("--out", default="out")
    ap.add_argument("--window", default="auto", choices=["auto", "ref4", "col3"])
    ap.add_argument("--dk", default="agency", choices=["agency", "exclude"])
    a = ap.parse_args()
    C = os.path.join(a.inputs, "census-2026-12-18")
    NAT, ESC = os.path.join(C, "National.xlsx"), os.path.join(C, "Employment Size Class.xlsx")
    SEC, URR = os.path.join(C, "Sector.xlsx"), os.path.join(C, "URR.xlsx")
    B83 = os.path.join(a.inputs, "later-note-83", "feds-ai-buildout-figure-data.xlsx")
    os.makedirs(a.out, exist_ok=True)
    lines = []

    def say(s=""):
        print(s)
        lines.append(s)

    dates = load_dates(NAT)

    # ---- Gate: the later note's Figure_8 (size classes, 4-period moving average) ----
    f8 = pd.read_excel(B83, sheet_name="Figure_8", header=None)
    hdr = list(f8.iloc[3])
    f8 = f8.iloc[4:].copy()
    f8 = f8[pd.to_datetime(f8[0], errors="coerce").notna()]
    classes = dict(zip("ABCDEFG", hdr[1:8]))
    esc = load_question(ESC, 7, "Yes", group_col=True)
    gate = {}
    for conv in ("ref4", "col3"):
        diffs, n = [], 0
        for _, r in f8.iterrows():
            per = window_periods(dates, r[0], conv)
            for j, g in enumerate("ABCDEFG"):
                ours = ma(esc[esc.group == g], per)
                diffs.append(abs(ours - float(r[j + 1])))
                n += 1
        diffs = np.array(diffs)
        gate[conv] = (n, int(np.sum(diffs <= 0.0051)), float(np.nanmax(diffs)))
    say("GATE: later note's sheet Figure_8, 4-period moving average by size class, all dates x 7 classes")
    for conv, (n, ok, mx) in gate.items():
        say(f"  {conv}: {ok} of {n} cells equal to the file's two decimals (|diff| <= 0.005); largest gap {mx:.3f}")
    first = f8.iloc[0]
    for conv in ("ref4", "col3"):
        per = window_periods(dates, first[0], conv)
        say(f"  first row {pd.Timestamp(first[0]).date()} under {conv}: periods {per}")
        for j, g in enumerate("ABCDEFG"):
            say(f"    {g} {classes[g]}: file {float(first[j+1]):.2f}  ours {ma(esc[esc.group == g], per):.2f}")
    if a.window == "auto":
        best = max(gate, key=lambda c: gate[c][1])
        if gate[best][1] < gate[best][0]:
            sys.exit(f"STOP (S2): no window convention reproduces the later note's Figure_8; the best, {best}, "
                     f"gives {gate[best][1]} of {gate[best][0]} cells")
        conv = best
    else:
        conv = a.window
    say(f"Window convention used: {conv}")
    yearend = pd.Timestamp("2025-12-28")
    per = window_periods(dates, yearend, conv)
    say(f"Year-end 2025 window: {per}")
    say("")

    # ---- Main output: national firm AI use rate, new wording ----
    yes = load_question(NAT, 7, "Yes")
    no = load_question(NAT, 7, "No")
    dk = load_question(NAT, 7, "Do not know")
    plan_yes = load_question(NAT, 28, "Yes")
    if a.dk == "exclude":
        m = yes.merge(no, on=["group", "period"], suffixes=("", "_no"))
        m["value"] = 100 * m["value"] / (m["value"] + m["value_no"])
        yes_used = m[["group", "period", "value"]]
    else:
        yes_used = yes
    main_val = ma(yes_used, per)
    singles = yes.set_index("period").reindex(per)["value"].tolist()
    say(f"MAIN OUTPUT: firm AI use rate, year-end 2025, {conv}, dk={a.dk}: {main_val:.3f} (single periods {singles})")
    pd.DataFrame([{"output": "firm AI use rate, year-end 2025", "window": " ".join(per), "convention": conv,
                   "dk": a.dk, "value": round(main_val, 4), "published": 18}]).to_csv(
        os.path.join(a.out, "main.csv" if (a.window == "auto" and a.dk == "agency") else f"main_{conv}_{a.dk}.csv"),
        index=False)

    # ---- Checks ----
    chk = []

    def check(name, ours, paper, rule, ok):
        chk.append((name, ours, paper, rule, "PASS" if ok else "MISS"))

    band = (18 * 0.96, 18 * 1.04)
    check("Main: firm AI use rate, year-end 2025 (Table 1; abstract; text on Figure 2)", f"{main_val:.3f}", "18",
          "within 4 percent of 18 (17.28 to 18.72)", band[0] <= main_val <= band[1])
    check("Main: rounds to the printed digits", f"{main_val:.3f}", "18", "round half up to integer equals 18",
          int(np.floor(main_val + 0.5)) == 18)
    check("Main: Figure 2 left panel, marker of use, read by eye", f"{main_val:.3f}", "about 17.5",
          "within 0.25 of the eye reading", abs(main_val - 17.5) <= 0.25)
    pv = ma(plan_yes, per)
    check("Planned use, next six months (accessible page: about 21)", f"{pv:.3f}", "21",
          "rounds to 21", int(np.floor(pv + 0.5)) == 21)
    check("Planned use (text on Figure 2: over 20 percent expect to use AI in H1 2026)", f"{pv:.3f}", "> 20",
          "greater than 20", pv > 20)
    dks = dk.set_index("period").reindex(per)["value"]
    check("Do not know, each of the four surveys (section on estimation differences: about 10-11 percent)",
          " ".join(f"{v:.1f}" for v in dks), "10 to 11", "each within 9.5 to 11.5",
          bool(((dks >= 9.5) & (dks <= 11.5)).all()))
    # Sectors (footnote 6; text on Figure 4)
    sec = load_question(SEC, 7, "Yes", group_col=True)
    for code, name, paper in [("72", "Accommodation and Food Services", 8), ("42", "Wholesale Trade", 13),
                              ("53", "Real Estate and Rental and Leasing", 24), ("51", "Information", 37),
                              ("54", "Professional, Scientific, and Technical Services", 33),
                              ("52", "Finance and Insurance", 30)]:
        v = ma(sec[sec.group == code], per)
        src = "footnote 6" if paper in (8, 13, 24, 37) else "text on Figure 4"
        check(f"Sector {code} {name} ({src})", f"{v:.3f}", str(paper), "rounds to the printed integer",
              (not np.isnan(v)) and int(np.floor(v + 0.5)) == paper)
    # Figure 3 left, group 1-49 = plain mean of classes A to D (note to Figure 3), against the later note's file
    g149 = np.mean([ma(esc[esc.group == g], per) for g in "ABCD"])
    f149 = np.mean([float(first[j + 1]) for j in range(4)])
    check("Figure 3 left, 1-49 employees, plain mean of A to D (note to Figure 3) vs later note's file",
          f"{g149:.3f}", f"{f149:.3f}", "within 0.01", abs(g149 - f149) <= 0.01)
    for g, j in (("E", 4), ("F", 5), ("G", 6)):
        v = ma(esc[esc.group == g], per)
        check(f"Figure 3 left, class {g} {classes[g]} vs later note's file", f"{v:.3f}", f"{float(first[j+1]):.2f}",
              "within 0.01", abs(v - float(first[j + 1])) <= 0.01)
    # Response counts (Appendix: about 20,000 on average for the four surveys leading up to year-end 2025)
    rc = pd.read_excel(URR, sheet_name="Response Count - National", header=None)
    rcd = {str(p).split(".")[0]: rc.iloc[1, i] for i, p in enumerate(rc.iloc[0])}
    avg = float(np.mean([float(rcd[p]) for p in per]))
    check("Average response count, the four surveys (Appendix: about 20,000)", f"{avg:.0f}", "about 20,000",
          "within 10 percent of 20,000", abs(avg - 20000) <= 2000)
    # Table 3: BTOS sample distribution by size class, "average response counts for the final four surveys of 2025"
    rce = pd.read_excel(URR, sheet_name="Response Count - Empsize", header=None)
    pcols = {str(p).split(".")[0]: i for i, p in enumerate(rce.iloc[0]) if str(p)[:1].isdigit()}
    cnt = {str(r[0]): r for _, r in rce.iloc[1:8].iterrows()}

    def dist(pers):
        tot = {g: np.mean([float(cnt[g][pcols[p]]) for p in pers]) for g in "ABCDEFG"}
        s = sum(tot.values())
        return [100 * (tot["A"] + tot["B"] + tot["C"] + tot["D"]) / s, 100 * tot["E"] / s,
                100 * tot["F"] / s, 100 * tot["G"] / s]
    allp = sorted(dates.period)
    t3_windows = {"year-end window (" + " ".join(per) + ")": per,
                  "four collected in 2025, with data (202520 202524 202525 202526)": ["202520", "202524", "202525", "202526"]}
    t3_diag = []
    for k, (lab, pers) in enumerate(t3_windows.items()):
        dd = dist(pers)
        if k == 0:
            ok = all(abs(x - y) <= 0.15 for x, y in zip(dd, [89.6, 5.1, 3.2, 2.2]))
            check(f"Table 3 BTOS distribution, {lab}", " ".join(f"{x:.1f}" for x in dd), "89.6 5.1 3.2 2.2",
                  "each within 0.15 point", ok)
        else:
            t3_diag.append(f"- Table 3 under the other reading of 'final four surveys of 2025', {lab}: "
                           + " ".join(f"{x:.1f}" for x in dd) + " (paper 89.6 5.1 3.2 2.2)")
    # Vintage: the third-party copies of December 2025 against today's file
    for f, pers in (("National-20251208.xlsx", ["202524"]), ("National-20251215.xlsx", ["202524", "202525"])):
        old = load_question(os.path.join(a.inputs, "eig-copies", f), 7, "Yes")
        o = old.set_index("period").reindex(pers)["value"].tolist()
        n_ = yes.set_index("period").reindex(pers)["value"].tolist()
        check(f"Vintage: {f} (third-party copy) vs release of 2026-12-18, periods {pers}",
              " ".join(map(str, n_)), " ".join(map(str, o)), "equal", o == n_)
    # Legacy wording: growth of 68 percent (3.9 points) for the year ending in September (abstract; text on Figure 2)
    leg = pd.read_excel(os.path.join(a.inputs, "eig-copies", "National-20251208.xlsx"), sheet_name="Response Estimates",
                        header=None, dtype=object)
    lh = [str(x).split(".")[0] for x in leg.iloc[0]]
    lrow = leg[(pd.to_numeric(leg[0], errors="coerce") == 7) & leg[1].astype(str).str.contains("producing goods")
               & (leg[3].astype(str).str.strip() == "Yes")]
    if len(lrow) != 1:
        sys.exit("STOP: legacy row not found once")
    lser = pd.DataFrame({"period": lh[4:], "value": [pct(v) for v in lrow.iloc[0, 4:]]})
    lser = lser[lser.period.str.isdigit()]
    ld = load_dates(os.path.join(a.inputs, "eig-copies", "National-20251208.xlsx"))
    lp = sorted(ld.period)
    # the last legacy point is 202520 (collection 2025-09-22 to 10-05, reference period 2025-09-08 to 09-21;
    # 202521 to 202523 lost to the shutdown)
    end, start = "202520", "202420"
    w_end = lp[lp.index(end) - 3: lp.index(end) + 1]
    w_start = lp[lp.index(start) - 3: lp.index(start) + 1]
    m1, m0 = ma(lser, w_end), ma(lser, w_start)
    check("Legacy series, year to September 2025: growth in percent (text on Figure 2: 68)", f"{100*(m1/m0-1):.2f}", "68",
          "rounds to 68", int(np.floor(100 * (m1 / m0 - 1) + 0.5)) == 68)
    check("Legacy series, year to September 2025: change in points (text on Figure 2: 3.9)", f"{m1-m0:.3f}", "3.9",
          "rounds to 3.9 at one decimal", abs(round(m1 - m0, 1) - 3.9) < 1e-9)
    say(f"Legacy windows: {w_start} -> {m0:.3f}; {w_end} -> {m1:.3f}")

    say("")
    say("CHECKS (ours | paper | rule | verdict)")
    for c in chk:
        say(f"- {c[0]}: ours {c[1]} | paper {c[2]} | {c[3]} | {c[4]}")

    # ---- Diagnostics (never the match) ----
    say("")
    say("DIAGNOSTICS (not used for the match)")
    for cv in ("ref4", "col3"):
        p2 = window_periods(dates, yearend, cv)
        say(f"- window {cv} {p2}: agency share {ma(yes, p2):.3f}")
    m = yes.merge(no, on=["group", "period"], suffixes=("", "_no"))
    m["value"] = 100 * m["value"] / (m["value"] + m["value_no"])
    say(f"- do not know excluded (Yes over Yes + No), window {per}: {ma(m[['group','period','value']], per):.3f}")
    for t in t3_diag:
        say(t)
    say("- the main output lands on a half (17.500): the verdict rests on the 4 percent band and the gate, "
        "not on the rounding rule alone; 17.500 is exact (four values with one decimal, sum 70.0)")
    say(f"- single new-wording periods 202524 to 202604: "
        + ", ".join(f"{r.period} {r.value}" for r in yes[yes.period <= "202604"].itertuples()))

    if a.window == "auto" and a.dk == "agency":
        with open(os.path.join(a.out, "checks.txt"), "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
