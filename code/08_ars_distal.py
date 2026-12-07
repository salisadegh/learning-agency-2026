"""08 - Sensitivity of distal comparisons to response style: distal variables residualised (within wave) on the
agreement-with-unrelated-items index, then BCH-adjusted means as in 06."""
import sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import stepthree as S3
from config import OUT; O = str(OUT); k = int(sys.argv[1])
A = pd.read_pickle(f'{O}/analysis.pkl'); F = pickle.load(open(f'{O}/final_k{k}.pkl', 'rb')); LAB = json.load(open(f'{O}/labels_k{k}.json')); names = LAB['names']
R = F['R']; cl = np.array([c if isinstance(c, str) else f'_id{i}' for i, c in zip(A.index, A['iso3'])], dtype=object)
out = {}
for v in ['z_outcomes', 'z_skills', 'Q35a_z', 'Q35e_z', 'Q12_z']:
    y = np.full(len(A), np.nan)
    for w in (1, 2):
        m = ((A.wave == w) & A[v].notna() & A['ars_z'].notna()).values
        b = np.polyfit(A.loc[m, 'ars_z'], A.loc[m, v], 1); r = A.loc[m, v] - np.polyval(b, A.loc[m, 'ars_z'])
        y[m] = (r - r.mean()) / r.std()
    ok = ~np.isnan(y); W, _, _ = S3.bch_weights(R[ok])
    res = S3.bch_means(y[ok], W, cl[ok]); res['pairs'] = {f'{names[a]} vs {names[b]}': S3.pairwise(res, a, b) for a in range(k) for b in range(a + 1, k)}
    out[v] = res; print(v, np.round(res['means'], 2), round(res['eta2'], 3))
json.dump(out, open(f'{O}/ars_distal_k{k}.json', 'w'), indent=1)
