"""06 - Auxiliary analyses for the selected solution.
(1) BCH-adjusted distal means (held-out composites, single study items, response-style index) pooled and by wave,
    country-cluster-robust SEs; (2) ML three-step multinomial logit on individual covariates + region, and with one
    country-level indicator at a time, country-cluster-robust SEs; (3) intraclass correlations of modal membership from
    null random-intercept logistic models (Gauss-Hermite quadrature); (4) country-level aggregate correlations.
usage: python 06_aux.py K"""
import sys, json, pickle, numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.special import expit, logsumexp
from scipy.stats import spearmanr, norm
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import stepthree as S3
from config import OUT; O = str(OUT); k = int(sys.argv[1])
A = pd.read_pickle(f'{O}/analysis.pkl'); F = pickle.load(open(f'{O}/final_k{k}.pkl', 'rb'))
LAB = json.load(open(f'{O}/labels_k{k}.json')); names = LAB['names']; ref = LAB['ref']
assert (F['index'] == A.index.values).all()
R = F['R']; W, Dm, s = S3.bch_weights(R)
out = dict(k=k, names=names, ref=ref, class_error=Dm.tolist())
# ---------------- (1) distal outcomes ----------------
DIST = {'z_outcomes': 'Perceived study outcomes', 'z_skills': 'Perceived skills development', 'Q35a_z': 'Study success (Q35a)',
        'Q35e_z': 'Study motivation (Q35e)', 'Q12_z': 'Employment confidence (Q12)', 'ars_z': 'Agreement with unrelated items (response-style index)'}
# clusters: identified country of study; respondents without an identified country form their own cluster
cl = np.array([c if isinstance(c, str) else f'_id{i}' for i, c in zip(A.index, A['iso3'])], dtype=object)
out['distal'] = {}
for v in DIST:
    res = {'pooled': S3.bch_means(A[v].values.astype(float), W, cl)}
    for w in (1, 2):
        m = A.wave.values == w
        Rw = R[m]; Ww, _, _ = S3.bch_weights(Rw)
        res[f'w{w}'] = S3.bch_means(A[v].values.astype(float)[m], Ww, cl[m])
    res['pairs'] = {f'{names[a]} vs {names[b]}': S3.pairwise(res['pooled'], a, b) for a in range(k) for b in range(a + 1, k)}
    out['distal'][v] = res
    print(v, 'pooled means', np.round(res['pooled']['means'], 2), 'eta2', round(res['pooled']['eta2'], 3),
          '| W1', np.round(res['w1']['means'], 2), '| W2', np.round(res['w2']['means'], 2), flush=True)
# ---------------- (2) three-step multinomial ----------------
Dreg = pd.read_pickle(f'{O}/covariates.pkl')
IND = ['w2', 'male', 'gender_other', 'age_z', 'master', 'doctoral', 'f_social', 'f_arts', 'f_natural', 'online', 'blended', 'public', 'fulltime', 'policy_yes', 'policy_dk']
REG = ['r_latam', 'r_mena', 'r_asia', 'r_ssa', 'r_other']
CV = {'hdi': 'HDI', 'lgdp': 'log GDP per capita', 'net': 'Internet users (%)', 'ter': 'Tertiary gross enrolment (%)'}
idx = A.index.get_indexer(Dreg.index); assert (idx >= 0).all()
Rr = R[idx]; sr = Rr.argmax(1)
# classification error matrix from the full sample (measurement model), applied to the regression subsample
def table(fit, cols):
    T = {}
    for j in fit['others']:
        T[names[j]] = {c: dict(b=float(fit['coef'][j, i + 1]), se=float(fit['se'][j, i + 1]), RRR=float(np.exp(fit['coef'][j, i + 1])),
                               lo=float(np.exp(fit['coef'][j, i + 1] - 1.96 * fit['se'][j, i + 1])), hi=float(np.exp(fit['coef'][j, i + 1] + 1.96 * fit['se'][j, i + 1])),
                               p=float(2 * norm.sf(abs(fit['coef'][j, i + 1] / fit['se'][j, i + 1]))),
                               se_ratio=float(fit['se'][j, i + 1] / fit['se_naive'][j, i + 1])) for i, c in enumerate(cols)}
    return T
Zm = Dreg[IND + REG].values.astype(float); g = np.array(Dreg['iso3'].astype(str).tolist(), dtype=object)
fit = S3.ml3step(Zm, sr, Dm, ref=ref, clusters=g)
out['M1'] = dict(n=fit['n'], n_countries=fit['n_clusters'], converged=fit['converged'], ll=fit['ll'], table=table(fit, IND + REG),
                 se_ratio_median=float(np.median([v['se_ratio'] for t in table(fit, IND + REG).values() for v in t.values()])))
print('M1 n', fit['n'], 'countries', fit['n_clusters'], 'median SE ratio', round(out['M1']['se_ratio_median'], 2), flush=True)
for nm, t in out['M1']['table'].items():
    print('  ', nm, {c: (round(v['RRR'], 2), round(v['p'], 3)) for c, v in t.items() if v['p'] < .05})
out['M1b'] = {}
for c in CV:
    m = Dreg[c + '_z'].notna().values
    f2 = S3.ml3step(Dreg.loc[m, IND + [c + '_z']].values.astype(float), sr[m], Dm, ref=ref, clusters=g[m])
    out['M1b'][c] = dict(n=f2['n'], n_countries=f2['n_clusters'], table={nm: t[c + '_z'] for nm, t in table(f2, IND + [c + '_z']).items()})
    print('M1b', CV[c], {nm: (round(v['RRR'], 2), round(v['lo'], 2), round(v['hi'], 2), round(v['p'], 3)) for nm, v in out['M1b'][c]['table'].items()}, flush=True)
# ---------------- (3) ICC from null random-intercept logits (Gauss-Hermite) ----------------
xg, wg = np.polynomial.hermite_e.hermegauss(40); lw = np.log(wg / np.sqrt(2 * np.pi))
def ri_null(y, grp):
    u, inv = np.unique(grp, return_inverse=True)
    n1 = np.bincount(inv, weights=y, minlength=len(u)); n0 = np.bincount(inv, minlength=len(u)) - n1
    def nll(th):
        b0, ls = th; sd = np.exp(ls); eta = b0 + sd * xg[None, :]
        ll = n1[:, None] * np.log(expit(eta)) + n0[:, None] * np.log(expit(-eta))
        return -logsumexp(ll + lw[None, :], axis=1).sum()
    o = minimize(nll, [np.log(y.mean() / (1 - y.mean())), np.log(.5)], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-6, maxiter=2000))
    sd = float(np.exp(o.x[1])); return dict(sd=sd, icc=float(sd ** 2 / (sd ** 2 + np.pi ** 2 / 3)), n_countries=int(len(u)))
cls = R.argmax(1)
_idc = A['iso3'].notna().values
out['ICC'] = {names[j]: ri_null((cls[_idc] == j).astype(float), np.array(A['iso3'][_idc].tolist(), dtype=object)) for j in range(k)}
print('ICC', {kk: round(v['icc'], 3) for kk, v in out['ICC'].items()}, flush=True)
# ---------------- (4) country-level aggregate (posterior-weighted shares; countries with n >= 30) ----------------
Dreg2 = Dreg.copy();
for j in range(k):
    Dreg2[f'pp{j}'] = Rr[:, j]
sh = Dreg2.groupby('iso3').agg(n=('w2', 'size'), **{f'pp{j}': (f'pp{j}', 'mean') for j in range(k)}, **{c: (c, 'first') for c in CV})
sh = sh[sh.n >= 30].dropna(subset=list(CV))
out['M4'] = dict(n_countries=int(len(sh)), respondents=int(sh.n.sum()),
                 rho={names[j]: {c: float(spearmanr(sh[c], sh[f'pp{j}']).correlation) for c in CV} for j in range(k)},
                 rho_p={names[j]: {c: float(spearmanr(sh[c], sh[f'pp{j}']).pvalue) for c in CV} for j in range(k)},
                 share_range={names[j]: [float(sh[f'pp{j}'].min()), float(sh[f'pp{j}'].median()), float(sh[f'pp{j}'].max())] for j in range(k)})
print('M4', out['M4']['n_countries'], {kk: {c: round(v, 2) for c, v in vv.items()} for kk, vv in out['M4']['rho'].items()})
sh.to_csv(f'{O}/country_shares_k{k}.csv')
from statsmodels.stats.multitest import multipletests
# registered corrections: Holm across the non-reference profile contrasts for each covariate; Holm across the four country-level models
oth = [names[j] for j in range(k) if j != ref]
for c in IND + REG:
    ps = [out['M1']['table'][nm][c]['p'] for nm in oth]; adj = multipletests(ps, method='holm')[1]
    for nm, a in zip(oth, adj): out['M1']['table'][nm][c]['p_holm'] = float(a)
for nm in oth:
    ps = [out['M1b'][c]['table'][nm]['p'] for c in CV]; adj = multipletests(ps, method='holm')[1]
    for c, a in zip(CV, adj): out['M1b'][c]['table'][nm]['p_holm'] = float(a)
# Benjamini-Hochberg across all pairwise distal contrasts (registered: Bonferroni or BH for Phase 6)
keys = [(v, pr) for v in DIST for pr in out['distal'][v]['pairs']]
adj = multipletests([out['distal'][v]['pairs'][pr]['p'] for v, pr in keys], method='fdr_bh')[1]
for (v, pr), a in zip(keys, adj): out['distal'][v]['pairs'][pr]['p_bh'] = float(a)
json.dump(out, open(f'{O}/aux_k{k}.json', 'w'), indent=1)
