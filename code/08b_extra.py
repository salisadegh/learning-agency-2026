"""08b - Additional registered or requested statistics: McDonald's omega, the agreement index's properties, cross-wave
prevalence in Europe, the high-engagement/high-awareness profile in solutions with five to eight profiles, the
distribution of limitation awareness across profiles, and the wave difference in age (Welch t, Hedges g)."""
import sys, os, json, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mixlpa as M
from config import OUT
from scipy.stats import chi2_contingency, ttest_ind
from sklearn.decomposition import FactorAnalysis
O = str(OUT); A = pd.read_pickle(f'{O}/analysis.pkl'); sp = json.load(open(f'{O}/spec.json')); spec = json.load(open(f'{O}/spec2.json'))
F = pickle.load(open(f'{O}/final_k3.pkl', 'rb')); LAB = json.load(open(f'{O}/labels_k3.json')); names = LAB['names']
out = {}
# (1) omega from a one-factor model on standardised items (complete cases), by wave
om = {}
for c, items in sp['ITEMS'].items():
    if len(items) < 3: continue
    om[c] = {}
    for w in (1, 2):
        X = A.loc[A.wave == w, items].apply(pd.to_numeric, errors='coerce').dropna(); Z = (X - X.mean()) / X.std()
        fa = FactorAnalysis(1, random_state=0).fit(Z.values); lam = np.abs(fa.components_[0]); psi = fa.noise_variance_
        om[c][f'w{w}'] = float(lam.sum() ** 2 / (lam.sum() ** 2 + psi.sum()))
out['omega'] = om
# (2) agreement index
ARS = ['Q35b', 'Q35c', 'Q35d', 'Q35f', 'Q35g', 'Q35h', 'Q35i', 'Q35j', 'Q35k', 'Q35l', 'Q35m', 'Q35n']
X = A[ARS].apply(pd.to_numeric, errors='coerce'); Cm = X.corr().values; iu = np.triu_indices(12, 1)
Xc = X.dropna(); k_ = 12; alpha = k_ / (k_ - 1) * (1 - Xc.var().sum() / Xc.sum(axis=1).var())
out['agreement_index'] = dict(mean_r=float(Cm[iu].mean()), min_r=float(Cm[iu].min()), max_r=float(Cm[iu].max()), alpha=float(alpha),
                              r_with={v: float(A[['ars_z', v]].corr().iloc[0, 1]) for v in ['Q35a_z', 'Q35e_z', 'Q12_z']})
# (3) Europe: cross-wave prevalence (modal and posterior)
m = (A.region == 'Europe').values; cls = F['cls']
t = pd.crosstab(A.wave.values[m], cls[m]); ch = chi2_contingency(t)
out['europe_prevalence'] = dict(n=int(m.sum()), modal_pct={str(w): (t.loc[w] / t.loc[w].sum() * 100).round(2).tolist() for w in (1, 2)},
                                posterior_pct={str(w): (F['R'][m & (A.wave.values == w)].mean(0) * 100).round(2).tolist() for w in (1, 2)},
                                chi2=float(ch[0]), df=int(ch[2]), p=float(ch[1]), V=float(np.sqrt(ch[0] / (t.values.sum() * (min(t.shape) - 1)))), names=names)
t2 = pd.crosstab(A.wave.values, cls); ch2 = chi2_contingency(t2)
out['all_prevalence_modal'] = dict(chi2=float(ch2[0]), df=int(ch2[2]), p=float(ch2[1]), V=float(np.sqrt(ch2[0] / (t2.values.sum() * (min(t2.shape) - 1)))))
# (4) high-engagement / high-awareness profile in solutions with 5-8 profiles
ea = []
for w in (1, 2):
    S = A[A.wave == w]; D = M.Data(S[spec['CONT']].values, S['cat'].values, C=5)
    for k in (5, 6, 7, 8):
        p = pickle.load(open(f'{O}/search_w{w}_equal_cat1_k{k}.pkl', 'rb'))['best']
        R = M.estep(D, p)[0][0]; V = M.profile_vectors(p, 0, spec['catz'][str(w)]); ag = p['P'][0][:, 3:].sum(1)
        for j in [j for j in range(k) if V[j, 0] > 0.3 and V[j, 6] > 0.3]:
            ok = S['ars_z'].notna().values
            ea.append(dict(wave=w, k=k, post_size=float(R[:, j].mean()), modal_size=float(np.mean(R.argmax(1) == j)), agree=float(ag[j]),
                           ars=float(np.sum(R[ok, j] * S['ars_z'].values[ok]) / np.sum(R[ok, j])), profile=V[j].tolist()))
out['engaged_aware'] = ea
# (5) who agrees that ChatGPT might mislead: distribution over profiles (posterior-weighted)
ag = (A['Q22e'] >= 4).values; Rw = F['R'][ag].sum(0) / ag.sum()
out['agreeers_by_profile'] = {names[j]: float(Rw[j]) for j in range(3)}
# (6) age by wave
a1 = A.loc[A.wave == 1, 'age']; a2 = A.loc[A.wave == 2, 'age']; tt = ttest_ind(a2, a1, equal_var=False)
sp_ = np.sqrt(((len(a1) - 1) * a1.var() + (len(a2) - 1) * a2.var()) / (len(a1) + len(a2) - 2)); g = (a2.mean() - a1.mean()) / sp_ * (1 - 3 / (4 * (len(a1) + len(a2)) - 9))
out['age_wave'] = dict(t=float(tt.statistic), df=float(tt.df), p=float(tt.pvalue), hedges_g=float(g))
# (7) countries (identified ISO codes)
out['countries_iso'] = {'all': int(A.iso3.nunique()), '1': int(A.loc[A.wave == 1, 'iso3'].nunique()), '2': int(A.loc[A.wave == 2, 'iso3'].nunique()),
                        'no_identified_country': int(A.iso3.isna().sum())}
json.dump(out, open(f'{O}/extra_k3.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'engaged_aware'}, indent=0)[:2500])
