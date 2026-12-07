"""12 - Perceived reliability of ChatGPT's information and the concern about being misled (analysis plan version 3).

Sections follow ANALYSIS_PLAN_V3_TRUST_CAUTION.md:
 A description by wave            B all users: random-intercept linear models
 C trusting students: random-intercept logistic models       D differences between waves
 E countries                      F robustness of the headline proportions
 G link to the registered three-profile model
Writes output/trust_caution.json, output/tc_country.csv, output/tc_item_corr.csv.
"""
import json, sys, os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlm, mixlpa as M
from config import OUT
from scipy import stats
from sklearn.decomposition import FactorAnalysis
import statsmodels.api as sm, statsmodels.formula.api as smf
from statsmodels.miscmodels.ordinal_model import OrderedModel

A = pd.read_pickle(OUT / 'analysis.pkl'); CV = pd.read_pickle(OUT / 'covariates.pkl'); SA = pd.read_pickle(OUT / 'sampleA.pkl')
R = {}
Q22 = [f'Q22{c}' for c in 'abcdefghij']; Q19 = [f'Q19{c}' for c in 'abcdefghij']; Q24 = [f'Q24{c}' for c in 'abcdefg']; Q18 = [f'Q18{c}' for c in 'abcdefghijkl']
SETS = dict(pr=['Q19e', 'Q24f', 'Q24g'], cap_o=[q for q in Q19 if q != 'Q19e'], sat_g=['Q24a', 'Q24d', 'Q24e'], con_o=[q for q in Q22 if q != 'Q22e'],
            use=['Q15'] + Q18)
for c in Q22 + Q19 + Q24 + Q18 + ['Q15', 'Q14', 'Q16']: A[c] = pd.to_numeric(A[c], errors='coerce')

def comp(d, items, need):
    s = d[items]; m = s.mean(axis=1); m[s.notna().sum(axis=1) < need] = np.nan; return m
A['pr'] = comp(A, SETS['pr'], 2); A['cap_o'] = comp(A, SETS['cap_o'], 5); A['sat_g'] = comp(A, SETS['sat_g'], 2); A['con_o'] = comp(A, SETS['con_o'], 5)
A['pr2'] = comp(A, ['Q19e', 'Q24g'], 2); A['use'] = A['use_intensity']
def zw(c): return A.groupby('wave')[c].transform(lambda s: (s - s.mean()) / s.std())
for c in ['pr', 'pr2', 'cap_o', 'sat_g', 'con_o', 'use', 'Q22e']: A['z' + c] = zw(c)
A = A.rename(columns={'zQ22e': 'zq'})
both = A.Q19e.notna() & A.Q24g.notna()
A['tg'] = np.where((A.Q19e >= 4) & (A.Q24g >= 4), 'trusting', np.where((A.Q19e <= 2) | (A.Q24g <= 2), 'doubting', 'intermediate')); A.loc[~both, 'tg'] = np.nan
A['q3'] = pd.cut(A.Q22e, [0, 2.5, 3.5, 5], labels=['disagree', 'neutral', 'agree']).astype(str)
A['agree'] = (A.Q22e >= 4).astype(float); A['reject'] = (A.Q22e <= 2).astype(float); A['T'] = (A.tg == 'trusting').astype(float); A.loc[A.tg.isna(), 'T'] = np.nan
A['paid'] = A.Q14.isin([2, 3]).astype(float); A.loc[A.Q14.isna(), 'paid'] = np.nan
A['cl'] = A['iso3'].astype(object); m_ = A['cl'].isna(); A.loc[m_, 'cl'] = ['_id%d' % i for i in A.index[m_]]
W = {1: A.wave == 1, 2: A.wave == 2}
def pc(x): return float(100 * x)
def ci(x, cl):
    r = mlm.cl_mean(x, cl); return dict(pct=pc(r['est']), lo=pc(r['lo']), hi=pc(r['hi']), n=r['n'])

# ------------------------------------------------------------------ A. description
def alpha(X):
    X = X.dropna(); k = X.shape[1]; return float(k / (k - 1) * (1 - X.var(ddof=1).sum() / X.sum(axis=1).var(ddof=1)))
def omega(X):
    X = X.dropna(); Z = (X - X.mean()) / X.std(); fa = FactorAnalysis(1, random_state=0).fit(Z.values); lam = np.abs(fa.components_[0])
    return float(lam.sum() ** 2 / (lam.sum() ** 2 + fa.noise_variance_.sum()))
R['n'] = dict(all=int(len(A)), w1=int(W[1].sum()), w2=int(W[2].sum()), with_tg={str(w): int((W[w] & A.tg.notna()).sum()) for w in (1, 2)})
R['reliability'] = {k: dict(n_items=len(v), **{f'alpha_w{w}': alpha(A.loc[W[w], v]) for w in (1, 2)}, **{f'omega_w{w}': (omega(A.loc[W[w], v]) if len(v) > 2 else None) for w in (1, 2)},
                              **{f'r_w{w}': (float(A.loc[W[w], v].corr().iloc[0, 1]) if len(v) == 2 else None) for w in (1, 2)}) for k, v in {**SETS, 'pr2': ['Q19e', 'Q24g']}.items()}
R['dist'] = {}
for q in ['Q22e', 'Q19e', 'Q24f', 'Q24g']:
    R['dist'][q] = {}
    for w in (1, 2):
        x = A.loc[W[w], q].dropna()
        R['dist'][q][str(w)] = dict(n=int(len(x)), pct=[pc((x == v).mean()) for v in range(1, 6)], mean=float(x.mean()), sd=float(x.std()),
                                    agree=ci((x >= 4).astype(float), A.loc[x.index, 'cl']), neutral=ci((x == 3).astype(float), A.loc[x.index, 'cl']), disagree=ci((x <= 2).astype(float), A.loc[x.index, 'cl']))
R['groups'] = {str(w): {g_: ci((A.loc[W[w] & A.tg.notna(), 'tg'] == g_).astype(float), A.loc[W[w] & A.tg.notna(), 'cl']) for g_ in ['trusting', 'intermediate', 'doubting']} for w in (1, 2)}
R['joint'] = {}
for w in (1, 2):
    d = A[W[w] & A.tg.notna()]; J = {}
    for g_ in ['trusting', 'intermediate', 'doubting']:
        s = d[d.tg == g_]
        J[g_] = dict(n=int(len(s)), **{c: ci((s.q3 == c).astype(float), s.cl) for c in ['agree', 'neutral', 'disagree']}, strongly_disagree=pc((s.Q22e == 1).mean()), strongly_agree=pc((s.Q22e == 5).mean()),
                     pct5=[pc((s.Q22e == v).mean()) for v in range(1, 6)], mean=float(s.Q22e.mean()))
    J['cells_pct_of_all'] = {g_: {c: pc(((d.tg == g_) & (d.q3 == c)).mean()) for c in ['agree', 'neutral', 'disagree']} for g_ in ['trusting', 'intermediate', 'doubting']}
    for q in ['Q19e', 'Q24g', 'Q24f']:
        k3 = pd.cut(d[q], [0, 2.5, 3.5, 5], labels=['disagree', 'neutral', 'agree']).astype(str)
        J['by_' + q] = {lv: dict(n=int((k3 == lv).sum()), **{c: pc((d.q3[k3 == lv] == c).mean()) for c in ['agree', 'neutral', 'disagree']}) for lv in ['agree', 'neutral', 'disagree']}
    R['joint'][str(w)] = J
# the ten concerns among trusting and other students
LAB22 = dict(zip(Q22, ['encourage unethical behaviour', 'encourage students to cheat', 'encourage students to plagiarize', 'threaten the ethics of the study',
                       'mislead with inaccurate information', 'invade privacy', 'reduce human interaction', 'replace formal education', 'increase social isolation',
                       'hinder learning by doing the work for students']))
R['concerns'] = {}
for w in (1, 2):
    d = A[W[w] & A.tg.notna()]; out = {}
    for q in Q22:
        s = d.dropna(subset=[q]); y = (s[q] >= 4).astype(float); X = np.column_stack([np.ones(len(s)), s['T']])
        r = mlm.cl_ols(y, X, s.cl); t = stats.t.ppf(.975, r['df'])
        out[q] = dict(label=LAB22[q], all=pc(y.mean()), trusting=pc(y[s['T'] == 1].mean()), others=pc(y[s['T'] == 0].mean()), gap=pc(r['coef'][1]), gap_lo=pc(r['coef'][1] - t * r['se'][1]),
                      gap_hi=pc(r['coef'][1] + t * r['se'][1]), mean=float(s[q].mean()), rho_pr=float(stats.spearmanr(s[q], s['pr'], nan_policy='omit')[0]))
    s = d.dropna(subset=Q22); dd = (s['Q22e'] >= 4).astype(float) - (s[[q for q in Q22 if q != 'Q22e']] >= 4).mean(axis=1)
    r = mlm.cl_ols(dd, np.column_stack([np.ones(len(s)), s['T']]), s.cl); t = stats.t.ppf(.975, r['df'])
    out['_specificity'] = dict(extra_gap=pc(r['coef'][1]), lo=pc(r['coef'][1] - t * r['se'][1]), hi=pc(r['coef'][1] + t * r['se'][1]), p=float(r['p'][1]),
                               mean_gap_other9=float(np.mean([out[q]['gap'] for q in Q22 if q != 'Q22e'])))
    R['concerns'][str(w)] = out
# item-level correlations with Q22e
rows = []
ITEMTXT = {'Q15': 'Extent of use in general'}
for q in ['Q15'] + Q18 + Q19 + Q24:
    blk = 'Use' if q in ['Q15'] + Q18 else ('Capability' if q in Q19 else 'Satisfaction')
    rows.append(dict(item=q, block=blk, **{f'rho_w{w}': float(stats.spearmanr(A.loc[W[w], q], A.loc[W[w], 'Q22e'], nan_policy='omit')[0]) for w in (1, 2)}))
pd.DataFrame(rows).to_csv(OUT / 'tc_item_corr.csv', index=False); R['item_corr'] = rows
CVARS = ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'zcon_o', 'ars_z', 'zq']
R['corr'] = {str(w): A.loc[W[w], CVARS].corr().round(4).values.tolist() for w in (1, 2)}; R['corr_vars'] = CVARS
R['vif'] = {str(w): dict(zip(['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z'], np.diag(np.linalg.inv(A.loc[W[w], ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z']].dropna().corr().values)).tolist())) for w in (1, 2)}
R['composite_desc'] = {c: {str(w): dict(mean=float(A.loc[W[w], c].mean()), sd=float(A.loc[W[w], c].std()), n=int(A.loc[W[w], c].notna().sum())) for w in (1, 2)} for c in ['pr', 'pr2', 'use', 'cap_o', 'sat_g', 'con_o', 'ars', 'Q22e']}
R['corr_spearman_q'] = {str(w): {c: float(stats.spearmanr(A.loc[W[w], c], A.loc[W[w], 'Q22e'], nan_policy='omit')[0]) for c in ['pr', 'pr2', 'use', 'cap_o', 'sat_g', 'con_o', 'ars', 'Q15', 'Q16']} for w in (1, 2)}

# ------------------------------------------------------------------ B. all users: linear random-intercept models
COVS = ['male', 'gender_other', 'age_z', 'master', 'doctoral', 'f_social', 'f_arts', 'f_natural', 'online', 'blended', 'public', 'fulltime', 'policy_yes', 'policy_dk']
REG = ['r_latam', 'r_mena', 'r_asia', 'r_ssa', 'r_other']
D = A.join(CV[COVS + REG + ['hdi', 'hdi_z']], how='inner')
D = D.dropna(subset=['ars_z', 'iso3', 'zpr', 'zuse', 'zcap_o', 'zsat_g', 'zcon_o', 'paid', 'tg']).copy(); D['w2'] = (D.wave == 2).astype(float); D['one'] = 1.0
R['n_model'] = dict(all=int(len(D)), w1=int((D.wave == 1).sum()), w2=int((D.wave == 2).sum()), countries=int(D.iso3.nunique()),
                    countries_w={str(w): int(D[D.wave == w].iso3.nunique()) for w in (1, 2)})
FOC = ['zpr', 'zuse', 'zcap_o', 'zsat_g']
def pack(r, names):
    # coefficients with cluster-robust (country) standard errors; model-based standard errors kept as se_model
    t = stats.t.ppf(.975, r['n_groups'] - 1)
    o = {nm: dict(b=float(r['coef'][i]), se=float(r['se_cluster'][i]), lo=float(r['coef'][i] - t * r['se_cluster'][i]), hi=float(r['coef'][i] + t * r['se_cluster'][i]), p=float(r['p_cluster'][i]),
                  se_model=float(r['se'][i]), p_model=float(r['p'][i])) for i, nm in enumerate(names)}
    o['_'] = {k: r[k] for k in ['icc', 'n', 'n_groups', 'sigma2_u', 'sigma2_e', 'r2_marginal'] if k in r}; return o
def lmm(d, xs):
    return pack(mlm.ri_lmm(d['zq'].values, d[['one'] + xs].values, d.iso3.values), ['Intercept'] + xs)
R['B'] = {}
for tag, d in [('w1', D[D.wave == 1]), ('w2', D[D.wave == 2]), ('pooled', D)]:
    ex = ['w2'] if tag == 'pooled' else []
    R['B'][tag] = dict(null=lmm(d, ex), a=lmm(d, FOC + ['ars_z'] + ex), b=lmm(d, FOC + ['ars_z'] + COVS + ['paid'] + ex), c=lmm(d, FOC + ['zcon_o', 'ars_z'] + COVS + ['paid'] + ex),
                       reg_composites=lmm(d, ['z_use_intensity', 'z_cap_perceived', 'z_trust_positive', 'ars_z'] + ex),
                       pr2=lmm(d.assign(zpr=d.zpr2), FOC + ['ars_z'] + COVS + ['paid'] + ex), single=lmm(d, ['zpr', 'ars_z'] + ex),
                       use_only=lmm(d, ['zuse', 'ars_z'] + ex))
    # within / between decomposition
    dd = d.copy()
    for c in FOC:
        dd[c + '_b'] = dd.groupby('iso3')[c].transform('mean'); dd[c + '_w'] = dd[c] - dd[c + '_b']
    R['B'][tag]['within_between'] = lmm(dd, [c + '_w' for c in FOC] + [c + '_b' for c in FOC] + ['ars_z'] + COVS + ['paid'] + ex)
    # ordinal (cumulative logit), country-clustered standard errors
    xs = FOC + ['ars_z'] + COVS + ['paid'] + ex
    om = OrderedModel(d['Q22e'].astype(int).values, d[xs].values, distr='logit').fit(method='bfgs', maxiter=500, disp=0)
    g = pd.factorize(d.iso3)[0]
    # cluster-robust sandwich from per-observation scores
    sc = om.model.score_obs(om.params); H = om.model.hessian(om.params); Hi = np.linalg.inv(H); Jn = len(np.unique(g))
    S = np.zeros((Jn, sc.shape[1]))
    for k in range(sc.shape[1]): S[:, k] = np.bincount(g, weights=sc[:, k], minlength=Jn)
    covr = Hi @ (S.T @ S * Jn / (Jn - 1)) @ Hi; ser = np.sqrt(np.diag(covr))
    R['B'][tag]['ordinal'] = {nm: dict(b=float(om.params[i]), se=float(ser[i]), OR=float(np.exp(om.params[i])), lo=float(np.exp(om.params[i] - 1.96 * ser[i])), hi=float(np.exp(om.params[i] + 1.96 * ser[i])),
                                       p=float(2 * stats.norm.sf(abs(om.params[i] / ser[i])))) for i, nm in enumerate(xs)}
# wave interaction (pooled)
dd = D.copy()
for c in FOC: dd[c + '_x_w2'] = dd[c] * dd.w2
R['B']['wave_interaction'] = lmm(dd, FOC + [c + '_x_w2' for c in FOC] + ['ars_z', 'w2'] + COVS + ['paid'])
# random slope of perceived reliability by country, and country-specific slopes
R['B']['slopes'] = {}
crow = []
for tag, d in [('w1', D[D.wave == 1]), ('w2', D[D.wave == 2])]:
    m = smf.mixedlm('zq ~ zpr + zuse + zcap_o + zsat_g + ars_z', d, groups=d['iso3'], re_formula='~zpr').fit(reml=True, method='powell')
    eb = pd.DataFrame({k: v for k, v in m.random_effects.items()}).T; sl = m.params['zpr'] + eb['zpr']
    big = d.groupby('iso3').size(); big = big[big >= 100].index; ols = {}
    for c in big:
        s = d[d.iso3 == c]; b = np.linalg.lstsq(s[['one', 'zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z']].values, s['zq'].values, rcond=None)[0]; ols[c] = float(b[1])
        crow.append(dict(iso3=c, wave=tag, n=int(len(s)), slope_pr=float(b[1]), slope_use=float(b[2]), eb_slope_pr=float(sl[c])))
    o = pd.Series(ols)
    R['B']['slopes'][tag] = dict(mean=float(m.params['zpr']), sd=float(np.sqrt(m.cov_re.loc['zpr', 'zpr'])), int_sd=float(np.sqrt(m.cov_re.iloc[0, 0])),
                                 eb_share_negative=float((sl < 0).mean()), eb_min=float(sl.min()), eb_max=float(sl.max()), n_countries=int(len(sl)),
                                 ols_n=int(len(o)), ols_share_negative=float((o < 0).mean()), ols_min=float(o.min()), ols_max=float(o.max()), ols_median=float(o.median()),
                                 ols_use_median=float(np.median([r_['slope_use'] for r_ in crow if r_['wave'] == tag])),
                                 ols_use_min=float(np.min([r_['slope_use'] for r_ in crow if r_['wave'] == tag])), ols_use_max=float(np.max([r_['slope_use'] for r_ in crow if r_['wave'] == tag])))
pd.DataFrame(crow).to_csv(OUT / 'tc_country_slopes.csv', index=False)

# ------------------------------------------------------------------ C. trusting students: logistic random-intercept models
XC = ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z'] + COVS + ['paid'] + REG
def pack_logit(r, names):
    o = {nm: dict(b=float(r['coef'][i]), se=float(r['se'][i]), OR=float(np.exp(r['coef'][i])), lo=float(np.exp(r['coef'][i] - 1.96 * r['se'][i])), hi=float(np.exp(r['coef'][i] + 1.96 * r['se'][i])),
                  p=float(r['p'][i])) for i, nm in enumerate(names)}
    o['_'] = {k: r[k] for k in ['icc', 'n', 'n_groups', 'sigma_u', 'll', 'll_logit', 'converged', 'boundary']}; return o
def cl_logit(d, y, xs):
    X = d[['one'] + xs].values; m = sm.Logit(d[y].values, X).fit(disp=0, maxiter=200, cov_type='cluster', cov_kwds={'groups': pd.factorize(d.iso3)[0]})
    return {nm: dict(b=float(m.params[i]), se=float(m.bse[i]), OR=float(np.exp(m.params[i])), p=float(m.pvalues[i])) for i, nm in enumerate(['Intercept'] + xs)}
R['C'] = {}
T = D[D.tg == 'trusting'].copy()
R['C']['n'] = dict(all=int(len(T)), w1=int((T.wave == 1).sum()), w2=int((T.wave == 2).sum()), countries=int(T.iso3.nunique()), region_n={r: {str(w): int(T[(T.wave == w)][r].sum()) for w in (1, 2)} for r in REG},
                   agree={str(w): pc(T[T.wave == w].agree.mean()) for w in (1, 2)}, reject={str(w): pc(T[T.wave == w].reject.mean()) for w in (1, 2)})
for tag, d in [('w1', T[T.wave == 1]), ('w2', T[T.wave == 2]), ('pooled', T)]:
    ex = ['w2'] if tag == 'pooled' else []
    R['C'][tag] = dict(agree=pack_logit(mlm.ri_logit(d.agree.values, d[['one'] + XC + ex].values, d.iso3.values), ['Intercept'] + XC + ex),
                       reject=pack_logit(mlm.ri_logit(d.reject.values, d[['one'] + XC + ex].values, d.iso3.values), ['Intercept'] + XC + ex),
                       agree_cluster=cl_logit(d, 'agree', XC + ex), reject_cluster=cl_logit(d, 'reject', XC + ex),
                       agree_plus_concern=pack_logit(mlm.ri_logit(d.agree.values, d[['one', 'zcon_o'] + XC + ex].values, d.iso3.values), ['Intercept', 'zcon_o'] + XC + ex),
                       agree_null=pack_logit(mlm.ri_logit(d.agree.values, d[['one'] + ex].values, d.iso3.values), ['Intercept'] + ex))
    print('C done', tag, flush=True)
# the same model among all users (for comparison)
R['C_all'] = {}
for tag, d in [('w1', D[D.wave == 1]), ('w2', D[D.wave == 2])]:
    R['C_all'][tag] = pack_logit(mlm.ri_logit(d.agree.values, d[['one'] + XC].values, d.iso3.values), ['Intercept'] + XC)
# descriptive percentages among trusting students by characteristic (full analytic sample where possible)
TT = A[A.tg == 'trusting'].join(CV[COVS + REG], how='left')
def by(d, col, levels):
    o = {}
    for nm, mask in levels.items():
        s = d[mask(d)]
        o[nm] = {str(w): (dict(n=int((s.wave == w).sum()), agree=pc(s[s.wave == w].agree.mean()), reject=pc(s[s.wave == w].reject.mean())) if (s.wave == w).sum() else None) for w in (1, 2)}
    return o
A['_useq'] = A.groupby('wave')['zuse'].transform(lambda s: pd.qcut(s, 4, labels=False)); A['_ars3'] = A.groupby('wave')['ars_z'].transform(lambda s: pd.qcut(s, 3, labels=False))
TT = A[A.tg == 'trusting'].join(CV[COVS + REG], how='left'); TT['useq'] = TT['_useq']
R['C']['by'] = dict(
    policy=by(TT, 'policy', {'yes': lambda d: d.policy_yes == 1, 'no': lambda d: (d.policy_yes == 0) & (d.policy_dk == 0), 'dont_know': lambda d: d.policy_dk == 1}),
    level=by(TT, 'level', {'bachelor': lambda d: (d.master == 0) & (d.doctoral == 0), 'master': lambda d: d.master == 1, 'doctoral': lambda d: d.doctoral == 1}),
    paid=by(TT, 'paid', {'free': lambda d: d.paid == 0, 'paid': lambda d: d.paid == 1}),
    use_quartile=by(TT, 'useq', {f'q{i + 1}': (lambda d, i=i: d.useq == i) for i in range(4)}),
    region=by(TT, 'region', {r: (lambda d, r=r: d.region == r) for r in ['Europe', 'Latin America & Caribbean', 'MENA', 'Asia', 'Sub-Saharan Africa']}),
    gender=by(TT, 'gender', {'female': lambda d: (d.male == 0) & (d.gender_other == 0), 'male': lambda d: d.male == 1}),
    ars_third=by(TT.assign(a3=TT['_ars3']), 'a3', {f't{i + 1}': (lambda d, i=i: d.a3 == i) for i in range(3)}))

AP = A[A.tg.notna()].join(CV[['policy_yes', 'policy_dk']], how='inner')
R['policy_all'] = {nm: {str(w): dict(n=int((m_(AP) & (AP.wave == w)).sum()), trusting=pc(AP[m_(AP) & (AP.wave == w)]['T'].mean()), agree=pc(AP[m_(AP) & (AP.wave == w)].agree.mean()), reject=pc(AP[m_(AP) & (AP.wave == w)].reject.mean())) for w in (1, 2)}
                   for nm, m_ in {'yes': lambda d: d.policy_yes == 1, 'no': lambda d: (d.policy_yes == 0) & (d.policy_dk == 0), 'dont_know': lambda d: d.policy_dk == 1}.items()}
# ------------------------------------------------------------------ D. differences between waves
A['unguarded'] = ((A.tg == 'trusting') & (A.reject == 1)).astype(float); A['cautious'] = ((A.tg == 'trusting') & (A.agree == 1)).astype(float)
A['rel_agree'] = (A.Q19e >= 4).astype(float); A['acc_agree'] = (A.Q24g >= 4).astype(float)
Dw = A.join(CV[COVS], how='inner').dropna(subset=['iso3', 'tg', 'paid']).copy(); Dw['w2'] = (Dw.wave == 2).astype(float)
cnt = Dw.groupby(['iso3', 'wave']).size().unstack(fill_value=0); keep = cnt[(cnt[1] >= 50) & (cnt[2] >= 50)].index
Dk = Dw[Dw.iso3.isin(keep)].copy()
R['D'] = dict(n_countries=int(len(keep)), n=int(len(Dk)), n_w={str(w): int((Dk.wave == w).sum()) for w in (1, 2)}, outcomes={})
def wave_diff(d, y, adj):
    X = [np.ones(len(d)), d.w2.values]
    if adj:
        X += [d[c].values for c in COVS + ['paid']]; dm = pd.get_dummies(d.iso3, drop_first=True).values.astype(float); X += [dm[:, k] for k in range(dm.shape[1])]
    r = mlm.cl_ols(d[y].values, np.column_stack(X), d.iso3.values); t = stats.t.ppf(.975, r['df'])
    return dict(diff=pc(r['coef'][1]), lo=pc(r['coef'][1] - t * r['se'][1]), hi=pc(r['coef'][1] + t * r['se'][1]), p=float(r['p'][1]), n=r['n'])
for y, sub in [('agree', None), ('reject', None), ('rel_agree', None), ('acc_agree', None), ('T', None), ('unguarded', None), ('cautious', None), ('agree', 'trusting'), ('reject', 'trusting')]:
    key = y + ('_among_trusting' if sub else '')
    dA = Dw if sub is None else Dw[Dw.tg == sub]; dK = Dk if sub is None else Dk[Dk.tg == sub]
    R['D']['outcomes'][key] = dict(w1=pc(dA[dA.wave == 1][y].mean()), w2=pc(dA[dA.wave == 2][y].mean()), raw=wave_diff(dA, y, False), raw_common=wave_diff(dK, y, False), adjusted=wave_diff(dK, y, True))

# ------------------------------------------------------------------ E. countries
Tc = A[(A.tg == 'trusting') & A.iso3.notna()]
g = Tc.groupby('iso3'); ct = pd.DataFrame(dict(n_trusting=g.size(), agree=g.agree.mean() * 100, reject=g.reject.mean() * 100))
allc = A[A.iso3.notna() & A.tg.notna()].groupby('iso3'); ct['n_users'] = allc.size(); ct['trusting_share'] = allc['T'].mean() * 100; ct['agree_all_users'] = allc.agree.mean() * 100
for w in (1, 2):
    gw = Tc[Tc.wave == w].groupby('iso3'); ct[f'n_trusting_w{w}'] = gw.size(); ct[f'agree_w{w}'] = gw.agree.mean() * 100; ct[f'reject_w{w}'] = gw.reject.mean() * 100
ct['hdi'] = CV.groupby('iso3').hdi.first(); ct['region'] = A.groupby('iso3').region.first(); ct['country'] = A.groupby('iso3').Q4.first()
ct = ct.sort_values('agree'); ct.to_csv(OUT / 'tc_country.csv')
c50 = ct[ct.n_trusting >= 50]; cb = ct[(ct.n_trusting_w1 >= 30) & (ct.n_trusting_w2 >= 30)]
R['E'] = dict(n_countries_50=int(len(c50)), agree_min=float(c50.agree.min()), agree_max=float(c50.agree.max()), agree_median=float(c50.agree.median()), agree_q1=float(c50.agree.quantile(.25)), agree_q3=float(c50.agree.quantile(.75)),
              n_below_50pct=int((c50.agree < 50).sum()), reject_min=float(c50.reject.min()), reject_max=float(c50.reject.max()), reject_median=float(c50.reject.median()),
              lowest=c50.head(3)[['agree', 'n_trusting']].round(1).reset_index().values.tolist(), highest=c50.tail(3)[['agree', 'n_trusting']].round(1).reset_index().values.tolist(),
              hdi_rho=float(stats.spearmanr(c50.agree, c50.hdi, nan_policy='omit')[0]), hdi_p=float(stats.spearmanr(c50.agree, c50.hdi, nan_policy='omit')[1]), hdi_n=int(c50.hdi.notna().sum()),
              stability_n=int(len(cb)), stability_rho=float(stats.spearmanr(cb.agree_w1, cb.agree_w2)[0]), stability_p=float(stats.spearmanr(cb.agree_w1, cb.agree_w2)[1]),
              stability_reject_rho=float(stats.spearmanr(cb.reject_w1, cb.reject_w2)[0]),
              trusting_share_min=float(c50.trusting_share.min()), trusting_share_max=float(c50.trusting_share.max()))

# ------------------------------------------------------------------ F. robustness of the headline proportions
s22 = A[Q22].nunique(axis=1) == 1; s19 = A[Q19].nunique(axis=1) == 1; s24 = A[Q24].nunique(axis=1) == 1
R['straightlining'] = dict(q22=pc(s22.mean()), q19=pc(s19.mean()), q24=pc(s24.mean()), any=pc((s22 | s19 | s24).mean()), q22_among_trusting=pc(s22[A.tg == 'trusting'].mean()))
a3 = A.groupby('wave')['ars_z'].transform(lambda s: pd.qcut(s, 3, labels=False))
def head(d, mask, base=None):
    o = {}
    for w in (1, 2):
        dw = d[d.wave == w]; s = dw[mask(dw)]; nb = len(dw) if base is None else int(base(dw).sum())
        o[str(w)] = None if len(s) == 0 else dict(n=int(len(s)), share=pc(len(s) / nb), agree=pc((s.Q22e >= 4).mean()), neutral=pc((s.Q22e == 3).mean()), reject=pc((s.Q22e <= 2).mean()))
    return o
prim = lambda d: (d.Q19e >= 4) & (d.Q24g >= 4)
F = {}
F['Primary definition (agree with Q19e and Q24g)'] = head(A, prim)
F['Agree with Q19e, Q24f and Q24g'] = head(A, lambda d: (d.Q19e >= 4) & (d.Q24g >= 4) & (d.Q24f >= 4))
F['Mean of Q19e, Q24f, Q24g at least 4'] = head(A, lambda d: d.pr >= 4)
F['Agree with Q19e only'] = head(A, lambda d: d.Q19e >= 4)
F['Agree with Q24g only'] = head(A, lambda d: d.Q24g >= 4)
F['Strongly agree with Q19e and Q24g'] = head(A, lambda d: (d.Q19e == 5) & (d.Q24g == 5))
A['_s22'] = s22; A['_sany'] = s22 | s19 | s24; A['_a3'] = a3
F['Excluding straight-liners in the concerns block'] = head(A[~A._s22], prim)
F['Excluding straight-liners in any of the three blocks'] = head(A[~A._sany], prim)
F['Lowest third of the agreement index'] = head(A[A._a3 == 0], prim)
F['Highest third of the agreement index'] = head(A[A._a3 == 2], prim)
F['Wave 2: used ChatGPT only'] = head(A[(A.wave == 1) | (A.multi_tool == 0)], prim); F['Wave 2: used ChatGPT only']['1'] = None
F['Wave 2: also used other generative AI tools'] = head(A[(A.wave == 2) & (A.multi_tool == 1)], prim)
U = SA[SA.user == 1].copy()
for c in ['Q19e', 'Q24g', 'Q24f', 'Q22e']: U[c] = pd.to_numeric(U[c], errors='coerce')
U = U.dropna(subset=['Q19e', 'Q24g', 'Q22e']); R['n_broad'] = dict(all=int(len(U)), w1=int((U.wave == 1).sum()), w2=int((U.wave == 2).sum()))
F['All ChatGPT users who answered the three items'] = head(U, prim)
for r in ['Europe', 'Latin America & Caribbean', 'MENA', 'Asia', 'Sub-Saharan Africa']:
    F['Region: ' + r] = head(A[A.region == r], prim)
# equal weight per country (countries with at least 30 trusting students in the wave)
eq = {}
for w in (1, 2):
    s = A[(A.wave == w) & prim(A) & A.iso3.notna()]; gg = s.groupby('iso3'); ok = gg.size() >= 30
    eq[str(w)] = dict(n=int(ok.sum()), share=None, agree=float((gg.agree.mean()[ok] * 100).mean()), neutral=float(((gg.apply(lambda x: (x.Q22e == 3).mean()))[ok] * 100).mean()), reject=float((gg.reject.mean()[ok] * 100).mean()))
F['Equal weight per country (countries with 30 or more trusting students; n = countries)'] = eq
R['F'] = F

# ------------------------------------------------------------------ G. link to the registered three-profile model
fk = json.load(open(OUT / 'final_k3.json')) if (OUT / 'final_k3.json').exists() else json.load(open(OUT.parent / 'results' / 'final_k3.json'))
lab = json.load(open(OUT / 'labels_k3.json')) if (OUT / 'labels_k3.json').exists() else json.load(open(OUT.parent / 'results' / 'labels_k3.json'))
spec = json.load(open(OUT / 'spec2.json')); CONT = spec['CONT']
Dm = M.Data(A[CONT].values, A['cat'].values, C=5)
pz = np.array(fk['profile_z'])           # k x 7 (six composites + expected z of the item)
prm0 = dict(w=np.array([fk['post_sizes']]), mu=pz[None, :, :6].copy(), var=np.ones((1, 3, 6)), P=np.array([fk['raw_means']['Q22e_probs']]))
try:
    fit = M.fit(Dm, prm0, var_mode='equal', rtol=1e-13, max_iter=20000)
    Rp = fit['R'][0]; cls = Rp.argmax(1); names = lab['names']
    R['G'] = dict(ll_refit=float(fit['ll']), ll_stored=float(fk['stats']['ll']), sizes_refit=Rp.mean(0).tolist(), sizes_stored=fk['post_sizes'], names=names)
    A['profile'] = [names[i] for i in cls]
    x = A[A.tg.notna()]
    R['G']['profile_within_group'] = {g_: {nm: pc((x[x.tg == g_].profile == nm).mean()) for nm in names} for g_ in ['trusting', 'intermediate', 'doubting']}
    R['G']['group_within_profile'] = {nm: {g_: pc((x[x.profile == nm].tg == g_).mean()) for g_ in ['trusting', 'intermediate', 'doubting']} for nm in names}
    R['G']['agree_trusting_by_profile'] = {nm: dict(n=int(((x.tg == 'trusting') & (x.profile == nm)).sum()), agree=pc(x[(x.tg == 'trusting') & (x.profile == nm)].agree.mean()),
                                                    reject=pc(x[(x.tg == 'trusting') & (x.profile == nm)].reject.mean())) for nm in names}
except Exception as e:
    R['G'] = dict(error=repr(e)); print('G failed:', repr(e))

json.dump(R, open(OUT / 'trust_caution.json', 'w'), indent=1, default=float)
print('saved', OUT / 'trust_caution.json')
