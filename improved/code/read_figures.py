"""Read the plotted BTOS points of Figures 2, 3 and 4 (left panels) of the note from the published images.

Run:  python3 -I code/read_figures.py [--inputs inputs] [--out out]

The value axis is calibrated on the axis tick marks. One pixel is 0.08 points in Figure 2, 0.10 in Figure 3 and
0.12 in Figure 4, so a reading is good to about that size. Solid and broken lines are read at the 51 survey periods
of the old series (seven periods lie between two date ticks). A period where a broken line has a gap, or where
another line of the panel covers it, is left out and counted.
Our estimates are not used here. Output: out/figure_readings.csv.
"""
import argparse
import os

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

GRAY, BLUE, NAVY, RED, GOLD = (128, 128, 128), (76, 114, 176), (0, 45, 94), (126, 74, 53), (184, 134, 11)
FIGS = {
    2: dict(ticks={24: 31, 20: 82, 16: 134, 12: 185, 8: 236, 4: 288},
            series={"adopted": GRAY, "planned": BLUE}),
    3: dict(ticks={32: 30, 28: 69, 24: 107, 20: 146, 16: 184, 12: 223, 8: 261, 4: 300},
            series={"1-49": GRAY, "50-99": BLUE, "100-249": NAVY, "250+": RED}),
    4: dict(ticks={36: 31, 32: 65, 28: 100, 24: 134, 20: 168, 16: 202, 12: 236, 8: 271, 4: 305},
            series={"54": GRAY, "52": BLUE, "62": NAVY, "31": RED, "44": GOLD}),
}
X_FIRST, X_LAST_TICK = 30, 360          # pixel columns of the date ticks 10/23 and 09/25 (49 periods apart)
LEGEND_BOTTOM = 160                     # the legend lies above this row and left of column 330

CAPTION_TOP = {2: 276, 3: 297, 4: 314}  # the caption "Legacy series" lies below this row, right of column 260


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", default="inputs")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    rows = []
    for n, f in FIGS.items():
        im = np.array(Image.open(os.path.join(a.inputs, "note-figures", f"figure{n}.png")).convert("RGB")).astype(int)
        v, y = np.array(list(f["ticks"])), np.array(list(f["ticks"].values()))
        slope, icpt = np.polyfit(y, v, 1)
        for name, col in f["series"].items():
            near = np.abs(im - np.array(col)).sum(2) <= 30
            # marker of the new series: pixels of the colour in the columns around the 12/25 tick
            # (largest connected patch, since the edges of black letters have grey pixels too)
            lab, m = ndimage.label(near[33:335, 405:424])
            big = 1 + int(np.argmax(ndimage.sum(near[33:335, 405:424], lab, range(1, m + 1))))
            ys = np.where(lab == big)[0]
            top, bot = ys.min() + 33, ys.max() + 33
            # bounding-box middle, except the triangle and the pentagon, whose drawn centre is lower or higher:
            # their readings are good to about one pixel more
            rows.append((n, name, "new", "", slope * (top + bot) / 2 + icpt))
            for k in range(51):
                x = X_FIRST + (X_LAST_TICK - X_FIRST) / 49 * k
                c = int(round(x))
                rr = np.where(near[:330, c])[0]              # the date ticks start at row 333
                if x >= 260:
                    rr = rr[rr < CAPTION_TOP[n]]
                if x < 330:
                    rr = rr[rr > LEGEND_BOTTOM]
                if len(rr) == 0 or rr.max() - rr.min() > 5:
                    continue
                rows.append((n, name, "old", k, slope * rr.mean() + icpt))
    d = pd.DataFrame(rows, columns=["figure", "series", "wording", "point", "reading"])
    d["reading"] = d.reading.round(3)
    os.makedirs(a.out, exist_ok=True)
    d.to_csv(os.path.join(a.out, "figure_readings.csv"), index=False)
    print(d.groupby(["figure", "series", "wording"]).size().unstack(), "\n", d[d.wording == "new"].to_string())


if __name__ == "__main__":
    main()
