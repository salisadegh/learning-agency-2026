"""00 - Analysis files for the reanalysis.
(1) analysis.pkl: ChatGPT users of Sample B with complete data on the seven pre-registered indicators; Limitation
    Awareness kept as its raw five-point category; held-out outcomes, single-item outcomes, the agreement
    (response-style) index and a Wave-2 multi-tool flag.
(2) covariates.pkl: individual covariates and country-level indicators for the profile-membership models.
Requires sampleB.pkl and spec.json from 00b_harmonise.py and the country files in data/country."""
import json, numpy as np, pandas as pd
from config import OUT, DATA
B = pd.read_pickle(OUT / 'sampleB.pkl'); sp = json.load(open(OUT / 'spec.json'))
IND7 = sp['IND7']
L = B[B[IND7].notna().all(axis=1)].copy()
CONT = ['z_use_intensity', 'z_cap_perceived', 'z_trust_positive', 'z_ethics_awareness', 'z_emo_positive', 'z_emo_negative']
keep = ['wave', 'region', 'iso3', 'Q4', 'age', 'Q22e'] + CONT + ['z_limitation_aware', 'z_outcomes', 'z_skills',
        'z_eth_reg', 'z_eth_integrity', 'z_eth_privacy', 'z_eth_norms', 'use_intensity', 'cap_perceived', 'trust_positive',
        'ethics_awareness', 'emo_positive', 'emo_negative', 'outcomes', 'skills', 'miss_rate']
qcols = [c for c in L.columns if c.startswith('Q') and c not in keep]
A = L[keep + qcols].copy()
A['cat'] = A['Q22e'].astype(int) - 1
catz = {}
for w in [1, 2]:
    s = A.loc[A.wave == w, 'Q22e']; catz[w] = [float((c - s.mean()) / s.std()) for c in range(1, 6)]
catz['pooled'] = [float(A.loc[A.Q22e == c, 'z_limitation_aware'].mean()) for c in range(1, 6)]
# agreement index: twelve study/personal statements unrelated to ChatGPT (at least 8 answered)
ARS = ['Q35b', 'Q35c', 'Q35d', 'Q35f', 'Q35g', 'Q35h', 'Q35i', 'Q35j', 'Q35k', 'Q35l', 'Q35m', 'Q35n']
X = A[ARS].apply(pd.to_numeric, errors='coerce')
A['ars'] = X.mean(axis=1).where(X.notna().sum(axis=1) >= 8)
A['ars_z'] = A.groupby('wave')['ars'].transform(lambda s: (s - s.mean()) / s.std())
A['multi_tool'] = ((A.wave == 2) & (A[['Q13b', 'Q13c', 'Q13d', 'Q13e', 'Q13f']].apply(pd.to_numeric, errors='coerce').fillna(0).sum(axis=1) > 0)).astype(int)
for v in ['Q35a', 'Q35e', 'Q12']:
    A[v] = pd.to_numeric(A[v], errors='coerce'); A[v + '_z'] = A.groupby('wave')[v].transform(lambda s: (s - s.mean()) / s.std())
A.to_pickle(OUT / 'analysis.pkl')
json.dump(dict(CONT=CONT, catz=catz, n=len(A), n_w1=int((A.wave == 1).sum()), n_w2=int((A.wave == 2).sum())), open(OUT / 'spec2.json', 'w'), indent=1)

# ---------------- covariates (as registered; Q15 excluded because it is part of the use-intensity indicator)
Dd = L.copy()
Dd['w2'] = (Dd['wave'] == 2).astype(int)
Dd['male'] = (Dd['Q2'] == 1).astype(int); Dd['gender_other'] = Dd['Q2'].isin([3, 4]).astype(int)
Dd['age_z'] = (Dd['age'] - Dd['age'].mean()) / Dd['age'].std()
Dd['master'] = (Dd['Q8'] == 2).astype(int); Dd['doctoral'] = (Dd['Q8'] == 3).astype(int)
Dd['f_social'] = (Dd['Q10'] == 2).astype(int); Dd['f_arts'] = (Dd['Q10'] == 1).astype(int); Dd['f_natural'] = (Dd['Q10'] == 4).astype(int)
Dd['online'] = (Dd['Q11'] == 2).astype(int); Dd['blended'] = (Dd['Q11'] == 3).astype(int)
Dd['public'] = (Dd['Q6'] == 1).astype(int); Dd['fulltime'] = (Dd['Q7'] == 1).astype(int)
Dd['policy_yes'] = (Dd['Q20'] == 1).astype(int); Dd['policy_dk'] = (Dd['Q20'] == 3).astype(int)   # institutional ChatGPT policy (ref: no)
Dd['region2'] = Dd['region'].replace({'North America': 'Other/NA-Oceania', 'Oceania': 'Other/NA-Oceania'})
for r, nm in [('Latin America & Caribbean', 'r_latam'), ('MENA', 'r_mena'), ('Asia', 'r_asia'), ('Sub-Saharan Africa', 'r_ssa'), ('Other/NA-Oceania', 'r_other')]:
    Dd[nm] = (Dd['region2'] == r).astype(int)
Dd = Dd.dropna(subset=['Q2', 'Q8', 'Q10', 'Q11', 'Q6', 'Q7', 'Q20', 'age', 'iso3'])
C = DATA / 'country'
def load_dp(path, col, year_max=2023, year_min=2015):
    d = pd.read_csv(path); d = d[(d.time <= year_max) & (d.time >= year_min)].sort_values('time'); return d.groupby('geo').last()[col]
hdi = load_dp(C / 'ddf--datapoints--hdi_human_development_index--by--geo--time.csv', 'hdi_human_development_index', 2022)
gdp = load_dp(C / 'wdi_ddf--datapoints--ny_gdp_pcap_cd--by--geo--time.csv', 'ny_gdp_pcap_cd', 2023)
net = load_dp(C / 'wdi_ddf--datapoints--it_net_user_zs--by--geo--time.csv', 'it_net_user_zs', 2023)
ter = load_dp(C / 'wdi_ddf--datapoints--se_ter_enrr--by--geo--time.csv', 'se_ter_enrr', 2023)
Dd['geo'] = Dd['iso3'].map(lambda x: {'XKX': 'kos'}.get(x, x.lower()))
cl = pd.DataFrame({'hdi': hdi, 'gdp': gdp, 'net': net, 'ter': ter}); cl['lgdp'] = np.log(cl['gdp'])
Dd = Dd.join(cl[['hdi', 'lgdp', 'net', 'ter']], on='geo')
ctab = Dd.groupby('iso3').agg(hdi=('hdi', 'first'), lgdp=('lgdp', 'first'), net=('net', 'first'), ter=('ter', 'first'))
for c in ['hdi', 'lgdp', 'net', 'ter']:     # standardised across countries (1 unit = 1 between-country SD)
    mu, sd = ctab[c].mean(), ctab[c].std(); Dd[c + '_z'] = (Dd[c] - mu) / sd
COV = ['w2', 'male', 'gender_other', 'age_z', 'master', 'doctoral', 'f_social', 'f_arts', 'f_natural', 'online', 'blended', 'public', 'fulltime', 'policy_yes', 'policy_dk',
       'r_latam', 'r_mena', 'r_asia', 'r_ssa', 'r_other', 'iso3', 'hdi', 'lgdp', 'net', 'ter', 'hdi_z', 'lgdp_z', 'net_z', 'ter_z']
Dd[COV].to_pickle(OUT / 'covariates.pkl')
print('analysis file', len(A), (A.wave == 1).sum(), (A.wave == 2).sum(), '| covariate file', len(Dd), Dd['iso3'].nunique(), 'countries')
