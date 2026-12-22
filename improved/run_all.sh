#!/bin/sh
# Downloads the public inputs, runs the chain, the checks and the test. About a minute.
set -e
cd "$(dirname "$0")"
rm -f out/main*.csv out/checks.txt out/checks_old_series.txt out/figure_readings.csv out/figure_comparison.csv
python3 -I code/fetch_inputs.py
python3 -I code/btos_ai.py
python3 -I code/btos_ai.py --window col3 > /dev/null
python3 -I code/btos_ai.py --dk exclude > /dev/null
python3 -I code/read_figures.py > /dev/null
python3 -I code/check_old_series.py
python3 -I test/test_gate_stop.py
