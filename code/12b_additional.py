"""12b - Additional analyses for the trust-and-concern study, added after the first results had been examined (see the
addendum to ANALYSIS_PLAN_V3_TRUST_CAUTION.md): both tails and mean differences for the ten concerns, polychoric
correlations and full cross-tabulations, response styles (extreme and midpoint responding), questionnaire language
versions, heterogeneity between countries, use by trust group / by kind of use, the reported-policy association
(country and institution fixed effects, specificity), data-quality screening and sampling facts.
Writes output/trust_caution_extra.json and output/tc_country_gaps.csv. Data preparation is taken from 12_trust_caution.py."""
import os, sys, json, re, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, '12_trust_caution.py')).read().split('# ------------------------------------------------------------------ A. description')[0])
from scipy.stats import multivariate_normal, norm, chi2
from config import DATA
X = {}
BASE = json.load(open(OUT / 'trust_caution.json'))
COVS = ['male', 'gender_other', 'age_z', 'master', 'doctoral', 'f_social', 'f_arts', 'f_natural', 'online', 'blended', 'public', 'fulltime', 'policy_yes', 'policy_dk']
REG = ['r_latam', 'r_mena', 'r_asia', 'r_ssa', 'r_other']
raw = pd.concat([pd.read_pickle(DATA / 'w1.pkl').assign(wave=1), pd.read_pickle(DATA / 'w2.pkl').assign(wave=2)], ignore_index=True)
assert (raw.loc[A.index, 'wave'].values == A.wave.values).all()
A['lang'] = raw.loc[A.index, 'source'].values
A['inst'] = raw.loc[A.index, 'Q5'].astype(str).str.lower().str.replace(r'[^\w ]', ' ', regex=True).str.replace(r'\s+', ' ', regex=True).str.strip().values
A.loc[A.inst.str.len() < 3, 'inst'] = np.nan; A.loc[A.inst.isin(['nan', 'none']) | A.inst.str.fullmatch(r'\d+', na=False), 'inst'] = np.nan
A['G3'] = A.tg; A['other'] = (A.tg != 'trusting').astype(float); A.loc[A.tg.isna(), 'other'] = np.nan
Q22o = [q for q in Q22 if q != 'Q22e']
for q in Q22: A['z_' + q] = A.groupby('wave')[q].transform(lambda s: (s - s.mean()) / s.std())
A['rel'] = A.Q22e - A[Q22o].mean(axis=1)
T_ = A[A.tg.notna()].copy()
assert abs(100 * T_[(T_.wave == 1) & (T_.tg == 'trusting')].agree.mean() - BASE['joint']['1']['trusting']['agree']['pct']) < 1e-9
def cdiff(d, y, x='T'):
    """difference in the mean of y between x = 1 and x = 0 with a country-clustered confidence interval"""
    s = d.dropna(subset=[y, x]); r = mlm.cl_ols(s[y].values.astype(float), np.column_stack([np.ones(len(s)), s[x].values.astype(float)]), s.cl.values); t = stats.t.ppf(.975, r['df'])
    return dict(diff=float(r['coef'][1]), lo=float(r['coef'][1] - t * r['se'][1]), hi=float(r['coef'][1] + t * r['se'][1]), p=float(r['p'][1]), n=int(r['n']))

# ------------------------------------------------------------------ 1. ten concerns: both tails, means, comparators
out = {}
for w in (1, 2):
    d = T_[T_.wave == w]; di = d[d.tg != 'doubting']; o = {}
    for q in Q22:
        s = d.assign(ag=(d[q] >= 4).astype(float), rj=(d[q] <= 2).astype(float), ne=(d[q] == 3).astype(float)); s.loc[s[q].isna(), ['ag', 'rj', 'ne']] = np.nan
        si = s[s.tg != 'doubting']
        o[q] = dict(endorse=cdiff(s, 'ag'), reject=cdiff(s, 'rj'), neutral=cdiff(s, 'ne'), mean_sd=cdiff(s, 'z_' + q), endorse_vs_intermediate=cdiff(si, 'ag'), reject_vs_intermediate=cdiff(si, 'rj'),
                    mean_sd_vs_intermediate=cdiff(si, 'z_' + q), reject_trusting=pc(s[s['T'] == 1].rj.mean()), reject_others=pc(s[s['T'] == 0].rj.mean()))
    s = d.dropna(subset=Q22).copy()
    s['rj_o'] = (s[Q22o] <= 2).mean(axis=1); s['ag_o'] = (s[Q22o] >= 4).mean(axis=1); s['z_o'] = s[['z_' + q for q in Q22o]].mean(axis=1); s['ne_o'] = (s[Q22o] == 3).mean(axis=1)
    s['rel_z'] = s['z_Q22e'] - s['z_o']
    o['_summary'] = dict(reject_other9=cdiff(s, 'rj_o'), endorse_other9=cdiff(s, 'ag_o'), neutral_other9=cdiff(s, 'ne_o'), mean_sd_other9=cdiff(s, 'z_o'), relative_z=cdiff(s, 'rel_z'),
                         relative_raw=cdiff(s, 'rel'), relative_raw_sd=float(s.rel.std()), n_reject_sig=int(sum(o[q]['reject']['lo'] > 0 for q in Q22o)),
                         n_mean_sig_neg=int(sum(o[q]['mean_sd']['hi'] < 0 for q in Q22o)))
    out[str(w)] = o
X['concerns2'] = out

# ------------------------------------------------------------------ 2. polychoric correlations and full cross-tabulations
def thresholds(x): p = np.clip(np.array([(x <= k).mean() for k in range(1, 5)]), 1e-6, 1 - 1e-6); return norm.ppf(p)
def polychoric(x, y):
    m = x.notna() & y.notna(); x = x[m].astype(int).values; y = y[m].astype(int).values
    a = np.r_[-8, thresholds(pd.Series(x)), 8]; b = np.r_[-8, thresholds(pd.Series(y)), 8]; N = np.zeros((5, 5))
    for i in range(5):
        for j in range(5): N[i, j] = ((x == i + 1) & (y == j + 1)).sum()
    def cellp(r):
        cdf = lambda u, v: multivariate_normal.cdf([u, v], mean=[0, 0], cov=[[1, r], [r, 1]])
        Cg = np.array([[cdf(a[i], b[j]) for j in range(6)] for i in range(6)])
        return np.clip(Cg[1:, 1:] - Cg[:-1, 1:] - Cg[1:, :-1] + Cg[:-1, :-1], 1e-12, None)
    res = optimize.minimize_scalar(lambda r: -(N * np.log(cellp(r))).sum(), bounds=(-.95, .95), method='bounded', options={'xatol': 1e-5})
    return float(res.x), N, cellp(float(res.x))
from scipy import optimize
X['poly'] = {}; X['tab5'] = {}
for w in (1, 2):
    d = A[A.wave == w]; X['poly'][str(w)] = {}; X['tab5'][str(w)] = {}
    for q in ['Q19e', 'Q24g', 'Q24f']:
        r, N, Pm = polychoric(d[q], d['Q22e'])
        X['poly'][str(w)][q] = dict(rho=r, obs_agree_given_agree=float(N[3:, 3:].sum() / N[3:].sum() * 100), exp_agree_given_agree=float(Pm[3:, 3:].sum() / Pm[3:].sum() * 100),
                                    obs_reject_given_agree=float(N[3:, :2].sum() / N[3:].sum() * 100), exp_reject_given_agree=float(Pm[3:, :2].sum() / Pm[3:].sum() * 100),
                                    joint_agree_both=float(N[3:, 3:].sum() / N.sum() * 100), indep_agree_both=float(N[3:].sum() / N.sum() * N[:, 3:].sum() / N.sum() * 100))
        X['tab5'][str(w)][q] = dict(n=N.sum(axis=1).astype(int).tolist(), rowpct=(N / N.sum(axis=1, keepdims=True) * 100).tolist())
    X['poly'][str(w)]['Q19e_Q24g'] = polychoric(d['Q19e'], d['Q24g'])[0]; X['poly'][str(w)]['Q24f_Q24g'] = polychoric(d['Q24f'], d['Q24g'])[0]

# ------------------------------------------------------------------ 3. response styles: extreme and midpoint responding on items unrelated to ChatGPT
STY = [f'Q35{c}' for c in 'abcdefghijklmn'] + [f'Q40{c}' for c in 'abcdefghijklmno']
S_ = A[STY].apply(pd.to_numeric, errors='coerce'); ok = S_.notna().sum(axis=1) >= 20
A['ers'] = (S_.isin([1, 5]).sum(axis=1) / S_.notna().sum(axis=1)).where(ok); A['mrs'] = ((S_ == 3).sum(axis=1) / S_.notna().sum(axis=1)).where(ok)
A['ers3'] = A.groupby('wave')['ers'].transform(lambda s: pd.qcut(s, 3, labels=False, duplicates='drop')); A['mrs3'] = A.groupby('wave')['mrs'].transform(lambda s: pd.qcut(s, 3, labels=False, duplicates='drop'))
A['ars3'] = A.groupby('wave')['ars_z'].transform(lambda s: pd.qcut(s, 3, labels=False))
T_ = A[A.tg.notna()].copy()
def grp_summary(d):
    o = {}
    for w in (1, 2):
        dw = d[d.wave == w]; t = dw[dw.tg == 'trusting']; ot = dw[dw.tg != 'trusting']; it = dw[dw.tg == 'intermediate']
        if len(t) == 0: o[str(w)] = None; continue
        o[str(w)] = dict(n=int(len(dw)), n_trusting=int(len(t)), share=pc(len(t) / len(dw)), agree=pc(t.agree.mean()), neutral=pc((t.Q22e == 3).mean()), reject=pc(t.reject.mean()),
                         agree_others=pc(ot.agree.mean()), reject_others=pc(ot.reject.mean()), agree_intermediate=pc(it.agree.mean()) if len(it) else None, reject_intermediate=pc(it.reject.mean()) if len(it) else None,
                         gap_agree=pc(t.agree.mean() - ot.agree.mean()), gap_reject=pc(t.reject.mean() - ot.reject.mean()),
                         rho=float(stats.spearmanr(dw.pr, dw.Q22e, nan_policy='omit')[0]), rel_pos=float(dw.rel.mean()))
    return o
X['styles'] = dict(n_items=len(STY), valid=pc(ok.mean()), ers_mean={str(w): float(A[A.wave == w].ers.mean()) for w in (1, 2)}, mrs_mean={str(w): float(A[A.wave == w].mrs.mean()) for w in (1, 2)},
                   ers={f't{i + 1}': grp_summary(T_[T_.ers3 == i]) for i in range(3)}, mrs={f't{i + 1}': grp_summary(T_[T_.mrs3 == i]) for i in range(3)},
                   ars={f't{i + 1}': grp_summary(T_[T_.ars3 == i]) for i in range(3)},
                   ers_by_group={str(w): {g_: float(T_[(T_.wave == w) & (T_.tg == g_)].ers.mean()) for g_ in ['trusting', 'intermediate', 'doubting']} for w in (1, 2)},
                   mrs_by_group={str(w): {g_: float(T_[(T_.wave == w) & (T_.tg == g_)].mrs.mean()) for g_ in ['trusting', 'intermediate', 'doubting']} for w in (1, 2)})

# ------------------------------------------------------------------ 4. questionnaire language versions
LANGN = {'EN': 'English', 'ES': 'Spanish', 'AR': 'Arabic', 'TR': 'Turkish', 'IT': 'Italian', 'JP': 'Japanese', 'HE': 'Hebrew'}
X['lang'] = {LANGN[l]: grp_summary(T_[T_.lang == l]) for l in LANGN}
X['lang_n'] = {LANGN[l]: {str(w): int(((A.lang == l) & (A.wave == w)).sum()) for w in (1, 2)} for l in LANGN}
# coefficient of perceived reliability by language version (pooled waves, Model 1 predictors, random intercept for country, cluster-robust)
D = A.join(CV[COVS + REG + ['hdi']], how='inner').dropna(subset=['ars_z', 'iso3', 'zpr', 'zuse', 'zcap_o', 'zsat_g', 'zcon_o', 'paid', 'tg']).copy(); D['w2'] = (D.wave == 2).astype(float); D['one'] = 1.0
assert len(D) == BASE['n_model']['all']
def lmm(d, xs, y='zq'):
    r = mlm.ri_lmm(d[y].values, d[['one'] + xs].values, d.iso3.values); t = stats.t.ppf(.975, max(r['n_groups'] - 1, 1))
    return {nm: dict(b=float(r['coef'][i]), se=float(r['se_cluster'][i]), lo=float(r['coef'][i] - t * r['se_cluster'][i]), hi=float(r['coef'][i] + t * r['se_cluster'][i]), p=float(r['p_cluster'][i])) for i, nm in enumerate(['Intercept'] + xs)} | {'_': dict(n=r['n'], n_groups=r['n_groups'], icc=r['icc'])}
M1 = ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z']; M2 = M1 + COVS + ['paid']
X['lang_model'] = {}
for l in LANGN:
    d = D[D.lang == l]
    if len(d) >= 300 and d.iso3.nunique() >= 3: X['lang_model'][LANGN[l]] = {k: v for k, v in lmm(d, M1 + ['w2']).items() if k in ('zpr', 'zuse', '_')}

# ------------------------------------------------------------------ 5. countries: differences between trusting and other students
rows = []
for c, d in T_[T_.iso3.notna()].groupby('iso3'):
    t = d[d.tg == 'trusting']; o = d[d.tg != 'trusting']
    if len(t) >= 50:
        rows.append(dict(iso3=c, country=d.Q4.iloc[0], region=d.region.iloc[0], n=len(d), n_trusting=len(t), agree_t=100 * t.agree.mean(), agree_o=100 * o.agree.mean(), reject_t=100 * t.reject.mean(), reject_o=100 * o.reject.mean(),
                         agree_all=100 * d.agree.mean(), main_lang=d.lang.value_counts().index[0], rho=float(stats.spearmanr(d.pr, d.Q22e, nan_policy='omit')[0])))
cg = pd.DataFrame(rows); cg['gap_agree'] = cg.agree_t - cg.agree_o; cg['gap_reject'] = cg.reject_t - cg.reject_o; cg.to_csv(OUT / 'tc_country_gaps.csv', index=False)
X['country2'] = dict(n=int(len(cg)), gap_agree_min=float(cg.gap_agree.min()), gap_agree_max=float(cg.gap_agree.max()), gap_agree_median=float(cg.gap_agree.median()), n_gap_agree_negative=int((cg.gap_agree < 0).sum()),
                     n_gap_agree_small=int((cg.gap_agree.abs() < 7.5).sum()), n_gap_agree_10=int((cg.gap_agree <= -10).sum()), gap_reject_min=float(cg.gap_reject.min()), gap_reject_max=float(cg.gap_reject.max()),
                     gap_reject_median=float(cg.gap_reject.median()), n_gap_reject_10=int((cg.gap_reject >= 10).sum()), n_gap_reject_positive=int((cg.gap_reject > 0).sum()),
                     n_agree_t_below50=int((cg.agree_t < 50).sum()), n_agree_o_below50=int((cg.agree_o < 50).sum()), n_agree_all_below50=int((cg.agree_all < 50).sum()),
                     n_more_agree_than_reject=int((cg.agree_t > cg.reject_t).sum()), rho_negative=int((cg.rho < 0).sum()), rho_min=float(cg.rho.min()), rho_max=float(cg.rho.max()), rho_median=float(cg.rho.median()),
                     smallest_gaps=cg.reindex(cg.gap_agree.abs().sort_values().index).head(6)[['country', 'gap_agree', 'n_trusting']].round(1).values.tolist(),
                     largest_gaps=cg.sort_values('gap_agree').head(4)[['country', 'gap_agree', 'n_trusting']].round(1).values.tolist())

# ------------------------------------------------------------------ 6. use: total and conditional associations, by trust group, by kind of use
U = {}
for tag, d in [('w1', D[D.wave == 1]), ('w2', D[D.wave == 2]), ('pooled', D)]:
    ex = ['w2'] if tag == 'pooled' else []
    U[tag] = dict(total=lmm(d, ['zuse', 'ars_z'] + ex)['zuse'], total_cov=lmm(d, ['zuse', 'ars_z'] + COVS + ['paid'] + ex)['zuse'], conditional=lmm(d, M2 + ex)['zuse'],
                  by_group={g_: (lmm(d[d.tg == g_], M2 + ex)['zuse'] | dict(n=int((d.tg == g_).sum()))) for g_ in ['trusting', 'intermediate', 'doubting']},
                  by_group_no_pr={g_: lmm(d[d.tg == g_], ['zuse', 'ars_z'] + COVS + ['paid'] + ex)['zuse'] for g_ in ['trusting', 'intermediate', 'doubting']})
dd = D.copy(); dd['gT'] = (dd.tg == 'trusting').astype(float); dd['gD'] = (dd.tg == 'doubting').astype(float); dd['use_x_T'] = dd.zuse * dd.gT; dd['use_x_D'] = dd.zuse * dd.gD
r = mlm.ri_lmm(dd.zq.values, dd[['one'] + M2 + ['w2', 'gT', 'gD', 'use_x_T', 'use_x_D']].values, dd.iso3.values); k = len(M2) + 4
b = r['coef'][[k, k + 1]]; V = r['cov_cluster'][np.ix_([k, k + 1], [k, k + 1])]; wald = float(b @ np.linalg.solve(V, b))
U['interaction'] = dict(use_x_trusting=float(b[0]), use_x_doubting=float(b[1]), wald=wald, df=2, p=float(chi2.sf(wald, 2)))
# item-level model (13 use items entered together, standardised within wave)
UI = ['Q15'] + Q18
for q in UI: D['u_' + q] = D.groupby('wave')[q].transform(lambda s: (s - s.mean()) / s.std())
U['items'] = {}
for tag, d in [('w1', D[D.wave == 1]), ('w2', D[D.wave == 2])]:
    d = d.dropna(subset=['u_' + q for q in UI]); xs = ['u_' + q for q in UI] + ['zpr', 'zcap_o', 'zsat_g', 'ars_z'] + COVS + ['paid']
    r = mlm.ri_lmm(d.zq.values, d[['one'] + xs].values, d.iso3.values); idx = list(range(1, 14)); b = r['coef'][idx]; V = r['cov_cluster'][np.ix_(idx, idx)]; wald = float(b @ np.linalg.solve(V, b))
    t = stats.t.ppf(.975, r['n_groups'] - 1)
    U['items'][tag] = dict(coef={q: dict(b=float(r['coef'][i + 1]), lo=float(r['coef'][i + 1] - t * r['se_cluster'][i + 1]), hi=float(r['coef'][i + 1] + t * r['se_cluster'][i + 1]), p=float(r['p_cluster'][i + 1])) for i, q in enumerate(UI)},
                           wald=wald, df=13, p=float(chi2.sf(wald, 13)), n=int(len(d)))
U['q15'] = {str(w): {str(v): dict(n=int(((A.wave == w) & (A.Q15 == v)).sum()), agree=pc(A[(A.wave == w) & (A.Q15 == v)].agree.mean()), reject=pc(A[(A.wave == w) & (A.Q15 == v)].reject.mean()),
                                  pr=float(A[(A.wave == w) & (A.Q15 == v)].pr.mean())) for v in range(1, 6)} for w in (1, 2)}
A['_useq'] = A.groupby('wave')['zuse'].transform(lambda s: pd.qcut(s, 4, labels=False))
U['quartile_all'] = {str(w): {f'q{i + 1}': dict(agree=pc(A[(A.wave == w) & (A._useq == i)].agree.mean()), reject=pc(A[(A.wave == w) & (A._useq == i)].reject.mean())) for i in range(4)} for w in (1, 2)}
X['use2'] = U

# ------------------------------------------------------------------ 7. reported institutional policy
Tm = D[D.tg == 'trusting'].copy(); P_ = {}
XP = ['policy_yes', 'policy_dk', 'zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z'] + [c for c in COVS if not c.startswith('policy')] + ['paid']
def fe(d, y, xs, fe_col):
    r = mlm.fe_ols(d[y].values, d[xs].values, d[fe_col].values, d.iso3.values); t = stats.t.ppf(.975, r['df'])
    return {nm: dict(b=pc(r['coef'][i]), lo=pc(r['coef'][i] - t * r['se'][i]), hi=pc(r['coef'][i] + t * r['se'][i]), p=float(r['p'][i])) for i, nm in enumerate(xs)} | {'_': dict(n=r['n'], n_fe=r['n_fe'])}
for tag, d in [('w1', Tm[Tm.wave == 1]), ('w2', Tm[Tm.wave == 2]), ('pooled', Tm)]:
    d = d.copy(); d['cw'] = d.iso3 + '_' + d.wave.astype(str)
    P_[tag] = dict(country_fe_agree=fe(d, 'agree', XP, 'cw'), country_fe_reject=fe(d, 'reject', XP, 'cw'))
Dall = D.copy(); Dall['cw'] = Dall.iso3 + '_' + Dall.wave.astype(str)
P_['all_users_fe'] = {tag: dict(agree=fe(d, 'agree', XP, 'cw'), reject=fe(d, 'reject', XP, 'cw')) for tag, d in [('w1', Dall[Dall.wave == 1]), ('w2', Dall[Dall.wave == 2]), ('pooled', Dall)]}
# institution-by-wave cells (normalised free-text institution names; cells with at least 40 respondents in the analytic sample)
A['cell'] = A.inst + '|' + A.wave.astype(str); cs = A.groupby('cell').size(); big = cs[cs >= 40].index
AP = A[A.cell.isin(big)].join(CV[['policy_yes', 'policy_dk']], how='inner')
gcell = AP.groupby('cell'); py = gcell.policy_yes.mean(); pn = 1 - py - gcell.policy_dk.mean()
tot_var = AP.policy_yes.var(); between = ((gcell.policy_yes.transform('mean') - AP.policy_yes.mean()) ** 2).mean()
Tc_ = Tm[Tm.index.isin(AP.index)].copy(); Tc_['cell'] = A.loc[Tc_.index, 'cell']
P_['institution'] = dict(n_cells=int(len(big)), n_respondents=int(len(AP)), share_of_sample=pc(len(AP) / len(A.join(CV[['policy_yes']], how='inner'))), median_yes=pc(py.median()), median_no=pc(pn.median()), median_dk=pc(gcell.policy_dk.mean().median()),
                         cells_both_10=pc(((py >= .10) & (pn >= .10)).mean()), between_cell_variance_share=pc(between / tot_var),
                         within_cell_agree={k: v for k, v in fe(Tc_, 'agree', XP, 'cell').items() if k in ('policy_yes', 'policy_dk', '_')},
                         within_cell_reject={k: v for k, v in fe(Tc_, 'reject', XP, 'cell').items() if k in ('policy_yes', 'policy_dk', '_')}, n_trusting=int(len(Tc_)))
# specificity: yes versus no on each of the ten concerns (trusting students; all users)
def pol_spec(d):
    d = d[(d.policy_dk == 0)].copy(); o = {}
    for q in Q22:
        s = d.dropna(subset=[q]).assign(ag=lambda x: (x[q] >= 4).astype(float)); o[q] = {k: (pc(v) if k in ('diff', 'lo', 'hi') else v) for k, v in cdiff(s, 'ag', 'policy_yes').items()}
    s = d.dropna(subset=Q22).copy(); s['dd'] = (s.Q22e >= 4).astype(float) - (s[Q22o] >= 4).mean(axis=1); s['oo'] = (s[Q22o] >= 4).mean(axis=1)
    o['_additional'] = {k: (pc(v) if k in ('diff', 'lo', 'hi') else v) for k, v in cdiff(s, 'dd', 'policy_yes').items()}; o['_other9'] = {k: (pc(v) if k in ('diff', 'lo', 'hi') else v) for k, v in cdiff(s, 'oo', 'policy_yes').items()}
    return o
P_['specificity_trusting'] = {str(w): pol_spec(Tm[Tm.wave == w]) for w in (1, 2)}; P_['specificity_all'] = {str(w): pol_spec(D[D.wave == w]) for w in (1, 2)}
X['policy2'] = P_

# ------------------------------------------------------------------ 8. data-quality screening and sampling facts
ci_ = A[A.iso3.notna()].groupby(['iso3', 'wave']).apply(lambda d: pd.Series(dict(n=len(d), r=d[['Q19e', 'Q24g']].corr().iloc[0, 1])))
bad = ci_[(ci_.n >= 100) & (ci_.r < .15)]; badkeys = set(bad.index)
A['_bad'] = [(i, w) in badkeys for i, w in zip(A.iso3, A.wave)]
vc = A.iso3.value_counts(); sh = vc / vc.sum(); both = set(A[A.wave == 1].inst.dropna()) & set(A[A.wave == 2].inst.dropna())
X['quality'] = dict(clusters=[dict(iso3=i, country=A[A.iso3 == i].Q4.iloc[0], wave=int(w), n=int(r_.n), r=float(r_.r), agree_all=pc(A[(A.iso3 == i) & (A.wave == w)].agree.mean())) for (i, w), r_ in bad.iterrows()],
                    n_country_waves_100=int((ci_.n >= 100).sum()), r_median=float(ci_[ci_.n >= 100].r.median()))
X['sampling'] = dict(top10_share=pc(sh.head(10).sum()), top10=[A[A.iso3 == i].Q4.iloc[0] for i in vc.head(10).index], n_countries=int(len(vc)), n_below_30=int((vc < 30).sum()), effective_n_countries=float(1 / (sh ** 2).sum()),
                     n_institutions=int(A.inst.nunique()), w2_from_w1_institutions=pc(A[(A.wave == 2) & A.inst.notna()].inst.isin(both).mean()), inst_missing=pc(A.inst.isna().mean()),
                     lang_share={LANGN[l]: pc((A.lang == l).mean()) for l in LANGN})

# ------------------------------------------------------------------ 9. further robustness rows for the main percentages
def head(d, mask=lambda d: (d.Q19e >= 4) & (d.Q24g >= 4)):
    o = {}
    for w in (1, 2):
        dw = d[(d.wave == w) & d.tg.notna()]; s = dw[mask(dw)]
        o[str(w)] = None if len(s) < 1 else dict(n=int(len(s)), share=pc(len(s) / len(dw)) if len(dw) else None, agree=pc((s.Q22e >= 4).mean()), neutral=pc((s.Q22e == 3).mean()), reject=pc((s.Q22e <= 2).mean()),
                                              strongly_agree=pc((s.Q22e == 5).mean()), strongly_reject=pc((s.Q22e == 1).mean()))
    return o
F2 = {}
for l in ['EN', 'ES', 'AR', 'TR', 'IT']: F2['Questionnaire in ' + LANGN[l]] = head(A[A.lang == l])
F2['Questionnaire in Hebrew or Japanese'] = head(A[A.lang.isin(['HE', 'JP'])])
F2['Excluding country-wave clusters with inconsistent responses'] = head(A[~A._bad])
for i, nm in enumerate(['Lowest', 'Middle', 'Highest']): F2[f'{nm} third of extreme responding'] = head(A[A.ers3 == i])
for i, nm in enumerate(['Lowest', 'Middle', 'Highest']): F2[f'{nm} third of midpoint responding'] = head(A[A.mrs3 == i])
X['F2'] = F2

# models with the flagged country-wave clusters excluded
D['_bad'] = [(i, w) in badkeys for i, w in zip(D.iso3, D.wave)]; Dg = D[~D['_bad']]
XCq = ['zpr', 'zuse', 'zcap_o', 'zsat_g', 'ars_z'] + COVS + ['paid'] + REG
def rlogit(d, y, xs):
    r = mlm.ri_logit(d[y].values, d[['one'] + xs].values, d.iso3.values)
    return {nm: dict(b=float(r['coef'][i]), OR=float(np.exp(r['coef'][i])), lo=float(np.exp(r['coef'][i] - 1.96 * r['se'][i])), hi=float(np.exp(r['coef'][i] + 1.96 * r['se'][i])), p=float(r['p'][i])) for i, nm in enumerate(['Intercept'] + xs)} | {'_': dict(n=int(r['n']), n_groups=int(r['n_groups']), sigma_u=float(r['sigma_u']))}
Tg = Dg[Dg.tg == 'trusting']
X['quality']['excluded'] = dict(
    n_excluded=int(D['_bad'].sum()),
    lmm={tag: {k: v for k, v in lmm(d, M2 + ex).items() if k in ('zpr', 'zuse', 'policy_yes', 'policy_dk', 'master', '_')} for tag, d, ex in [('w1', Dg[Dg.wave == 1], []), ('w2', Dg[Dg.wave == 2], []), ('pooled', Dg, ['w2'])]},
    null_icc={tag: float(mlm.ri_lmm(d.zq.values, d[['one']].values, d.iso3.values)['icc']) for tag, d in [('w1', Dg[Dg.wave == 1]), ('w2', Dg[Dg.wave == 2])]},
    logit_agree={k: v for k, v in rlogit(Tg, 'agree', XCq + ['w2']).items() if k in ('zpr', 'zuse', 'master', 'policy_yes', 'policy_dk', 'zsat_g', 'ars_z', '_')},
    logit_reject={k: v for k, v in rlogit(Tg, 'reject', XCq + ['w2']).items() if k in ('zpr', 'zcap_o', 'zsat_g', 'master', 'policy_yes', 'policy_dk', 'r_ssa', '_')})
est = A[(A.iso3 == 'EST') & (A.wave == 1) & A.tg.notna()]; e_t = est[est.tg == 'trusting']
X['quality']['estonia_w1'] = dict(n=int(len(est)), n_trusting=int(len(e_t)), agree=pc(e_t.agree.mean()), reject=pc(e_t.reject.mean()))

# ------------------------------------------------------------------ 10. Holm adjustment for the pooled models among students in the high-reliability group
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r_, i in enumerate(o): run = max(run, (m - r_) * p[i]); adj[i] = min(1.0, run)
    return adj
CB = BASE['C']; fam = [k for k in CB['pooled']['agree'] if k not in ('Intercept', '_', 'w2')]; H_ = {}
for oc in ['agree', 'reject']:
    pm = holm([CB['pooled'][oc][k]['p'] for k in fam]); pcl = holm([CB['pooled'][oc + '_cluster'][k]['p'] for k in fam])
    H_[oc] = {k: dict(p=float(CB['pooled'][oc][k]['p']), p_holm=float(a), p_cluster=float(CB['pooled'][oc + '_cluster'][k]['p']), p_cluster_holm=float(b), OR_cluster=float(CB['pooled'][oc + '_cluster'][k]['OR']),
                      same_sign=bool(CB['w1'][oc][k]['b'] * CB['w2'][oc][k]['b'] > 0), consistent=bool(a < .05 and CB['w1'][oc][k]['b'] * CB['w2'][oc][k]['b'] > 0),
                      consistent_cluster=bool(a < .05 and b < .05 and CB['w1'][oc][k]['b'] * CB['w2'][oc][k]['b'] > 0)) for k, a, b in zip(fam, pm, pcl)}
X['holm'] = dict(n_tests=len(fam), **H_)
json.dump(X, open(OUT / 'trust_caution_extra.json', 'w'), indent=1, default=float)
print('saved', OUT / 'trust_caution_extra.json')
