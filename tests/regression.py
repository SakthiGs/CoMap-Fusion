"""Verify replay aggregate regression against the archived RC1 results."""
from pathlib import Path
import numpy as np
import pandas as pd
expected=pd.read_csv(Path(__file__).resolve().parents[1]/'results/metrics.csv')
actual=pd.read_csv('outputs/fusion_metrics.csv')
keys=['scenario','method','scope']
a=expected.merge(actual,on=keys,suffixes=('_expected','_actual'),validate='one_to_one')
assert len(a)==len(expected)==len(actual)
for k in expected.columns.difference(keys):
 np.testing.assert_allclose(a[k+'_expected'],a[k+'_actual'],rtol=1e-8,atol=1e-8,err_msg=k)
print('PASS: all archived aggregate metrics reproduced')
