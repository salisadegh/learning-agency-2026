"""05 - Descriptives: sample composition by wave, internal consistency, indicator correlations, mass points."""
import json, numpy as np, pandas as pd
from scipy.stats import chi2_contingency
from config import OUT; O = str(OUT)
A = pd.read_pickle(f'{O}/analysis.pkl'); spec = json.load(open(f'{O}/spec.json'))
ITEMS = spec['ITEMS']; out = {}
def cramer(t):
    c = chi2_contingency(t)[0]; n = t.values.sum(); return float(np.sqrt(c / (n * (min(t.shape) - 1))))
A['gender'] = A['Q2'].map({1: 'Male', 2: 'Female', 3: 'Other/not stated', 4: 'Other/not stated'})
A['level'] = A['Q8'].map({1: 'Bachelor', 2: 'Master', 3: 'Doctoral'})
A['field'] = A['Q10'].map({1: 'Arts & humanities', 2: 'Social sciences', 3: 'Applied sciences', 4: 'Natural & life sciences'})
A['mode'] = A['Q11'].map({1: 'Classroom', 2: 'Online', 3: 'Blended'})
comp = {}
for var in ['gender', 'level', 'field', 'mode', 'region']:
    t = pd.crosstab(A[var], A['wave']); pct = (t / t.sum() * 100).round(1)
    comp[var] = dict(pct_w1=pct[1].to_dict(), pct_w2=pct[2].to_dict(), pct_all=(t.sum(1) / t.values.sum() * 100).round(1).to_dict(), V=cramer(t), n_valid=int(t.values.sum()))
comp['age'] = {w: dict(mean=float(A.loc[A.wave == w, 'age'].mean()), sd=float(A.loc[A.wave == w, 'age'].std())) for w in (1, 2)}
comp['age']['all'] = dict(mean=float(A['age'].mean()), sd=float(A['age'].std()))
comp['n'] = {1: int((A.wave == 1).sum()), 2: int((A.wave == 2).sum()), 'all': len(A)}
comp['countries'] = {1: int(A.loc[A.wave == 1, 'Q4'].nunique()), 2: int(A.loc[A.wave == 2, 'Q4'].nunique()), 'all': int(A['Q4'].nunique())}
out['composition'] = comp
def alpha(df):
    df = df.dropna(); k = df.shape[1]
    return float(k / (k - 1) * (1 - df.var().sum() / df.sum(1).var()))
rel = {}
for c, items in ITEMS.items():
    rel[c] = dict(n_items=len(items), **{f'alpha_w{w}': (alpha(A.loc[A.wave == w, items]) if len(items) > 1 else None) for w in (1, 2)})
out['reliability'] = rel
IND = ['z_use_intensity', 'z_cap_perceived', 'z_trust_positive', 'z_limitation_aware', 'z_ethics_awareness', 'z_emo_positive', 'z_emo_negative', 'z_outcomes', 'z_skills']
out['corr_pooled'] = A[IND].corr().round(3).to_dict()
out['corr_w1'] = A.loc[A.wave == 1, IND].corr().round(3).to_dict(); out['corr_w2'] = A.loc[A.wave == 2, IND].corr().round(3).to_dict()
# mass points: share of respondents giving the identical response to every item of a composite (straight-lining within composite)
mp = {}
for c in ['use_intensity', 'cap_perceived', 'trust_positive', 'ethics_awareness', 'emo_positive', 'emo_negative']:
    it = ITEMS[c]; X = A[it]
    same = X.nunique(axis=1, dropna=True).eq(1) & X.notna().sum(1).ge(2)
    vc = A.loc[same, it[0]].value_counts(normalize=False)
    top = A[c].round(4).value_counts(normalize=True).head(1)
    mp[c] = dict(share_identical=float(same.mean()), modal_value=float(top.index[0]), share_at_modal=float(top.iloc[0]),
                 identical_by_value={int(k): float(v / len(A)) for k, v in vc.items()})
out['mass_points'] = mp
for v in ['Q35a', 'Q35e', 'Q12']:
    out.setdefault('distal_items', {})[v] = dict(n=int(A[v].notna().sum()), mean=float(A[v].mean()), sd=float(A[v].std()))
json.dump(out, open(f'{O}/desc.json', 'w'), indent=1, default=str)
print(json.dumps({k: out[k] for k in ['reliability', 'mass_points']}, indent=1)[:3000])
print(comp['n'], comp['countries'], {k: round(v['V'], 3) for k, v in comp.items() if isinstance(v, dict) and 'V' in v})
