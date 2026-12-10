"""Check replay aggregate regression against the archived RC1 results."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--expected", type=Path, default=Path(__file__).resolve().parents[1] / "results/metrics.csv")
parser.add_argument("--actual", type=Path, default=Path("outputs/fusion_metrics.csv"))
args = parser.parse_args()
expected = pd.read_csv(args.expected)
actual = pd.read_csv(args.actual)
keys = ["scenario", "method", "scope"]
assert set(expected.columns) == set(actual.columns), "Metric schema mismatch"
a = expected.merge(actual, on=keys, suffixes=("_expected", "_actual"), validate="one_to_one")
assert len(a) == len(expected) == len(actual), "Metric rows do not match"
columns = list(expected.columns.difference(keys))
for k in columns:
    np.testing.assert_allclose(a[k+"_expected"], a[k+"_actual"], rtol=1e-8, atol=1e-8, err_msg=k)
print(f"PASS: all archived aggregate metrics reproduced ({len(a)} rows, {len(a)*len(columns)} numeric values)")
