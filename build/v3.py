"""Values and formatters for the version-3 documents (perceived reliability and the concern about misleading
information). Every number in the manuscript and supplements is taken from output/trust_caution.json and
output/trust_caution_extra.json, the country, language and item files written by code/12_trust_caution.py,
code/12b_additional.py and code/13_figures_tc.py, the result files of the registered person-centred analysis
(results/*.json) and the version-2 tables (results/lpa_tables_v2.json)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from paths import R as ROOT
import json, numpy as np, pandas as pd
O = str(ROOT) + '/output'; RES = str(ROOT) + '/results'
def rfile(name): return f'{O}/{name}' if os.path.exists(f'{O}/{name}') else f'{RES}/{name}'
R = json.load(open(rfile('trust_caution.json'))); X = json.load(open(rfile('trust_caution_extra.json')))
OLD = json.load(open(f'{RES}/lpa_tables_v2.json'))
FK = json.load(open(f'{RES}/final_k3.json')); LAB = json.load(open(f'{RES}/labels_k3.json'))
COUNTRY = pd.read_csv(rfile('tc_country.csv')); ITEMS = pd.DataFrame(R['item_corr']); ITEMTXT = json.load(open(rfile('tc_item_text.json')))
MINUS = '−'

def _nz(s): return s.lstrip('-') if float(s) == 0 else s          # no negative zero
def n1(x): return _nz(f'{x:.1f}').replace('-', MINUS)
def n2(x): return _nz(f'{x:.2f}').replace('-', MINUS)
def n3(x): return _nz(f'{x:.3f}').replace('-', MINUS)
def n0(x): return _nz(f'{x:.0f}').replace('-', MINUS)
def p0(x, d=2):
    s = _nz(f'{x:.{d}f}'); neg = s.startswith('-'); s = s.lstrip('-')
    if s.startswith('0'): s = s[1:]
    return (MINUS if neg else '') + s
def comma(x): return f'{x:,.0f}'.replace('-', MINUS)
def pv(p, eq=True):
    if p < .001: return '< .001'
    return ('= ' if eq else '') + p0(p, 3)
def pci(d, d1=1):            # percentage with interval
    return f"{d['pct']:.{d1}f}% (95% CI {d['lo']:.{d1}f}–{d['hi']:.{d1}f})"
def pci_s(d):                # short form for tables
    return f"{d['pct']:.1f} [{d['lo']:.1f}, {d['hi']:.1f}]"
def bci(m): return f"{n2(m['b'])} [{n2(m['lo'])}, {n2(m['hi'])}]"
def orci(m): return f"{m['OR']:.2f} [{m['lo']:.2f}, {m['hi']:.2f}]"
def star(p): return '***' if p < .001 else ('**' if p < .01 else ('*' if p < .05 else ''))
def signed1(x): return ('+' if float(f'{x:.1f}') > 0 else '') + n1(x)
def signed2(x): return ('+' if float(f'{x:.2f}') > 0 else '') + n2(x)
def dci(d, f=None, scale=1.0):      # difference with interval, e.g. from cdiff() in 12b
    f = f or n1; return f"{f(scale * d['diff'])} [{f(scale * d['lo'])}, {f(scale * d['hi'])}]"
def wilson(p, n, z=1.96):
    p = p / 100; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return 100 * (c - h), 100 * (c + h)

W = ('1', '2')
J = R['joint']; DIST = R['dist']; GR = R['groups']; CON = R['concerns']; B = R['B']; C = R['C']; D = R['D']; E = R['E']; F = R['F']; G = R['G']
Q22 = [q for q in CON['1'] if not q.startswith('_')]
gaps_other = {w: [CON[w][q]['gap'] for q in Q22 if q != 'Q22e'] for w in W}
rank_mislead = {w: sorted(Q22, key=lambda q: -CON[w][q]['all']).index('Q22e') + 1 for w in W}
PRI = ('Q19e', 'Q24f', 'Q24g')
it_other = ITEMS[~ITEMS.item.isin(PRI)]; it_use = ITEMS[ITEMS.block == 'Use']
def rho(q, w): return float(ITEMS.loc[ITEMS.item == q, f'rho_w{w}'].iloc[0])
c50 = COUNTRY[COUNTRY.n_trusting >= 50].sort_values('agree')
GLAB = [('trusting', 'High perceived reliability'), ('intermediate', 'Intermediate'), ('doubting', 'Low perceived reliability')]
C2 = X['concerns2']; POLY = X['poly']; STY = X['styles']; LANG = X['lang']; LMOD = X['lang_model']; CO2 = X['country2']; USE = X['use2']; POL2 = X['policy2']; QUAL = X['quality']; SAMP = X['sampling']; F2 = X['F2']; HOLM = X['holm']
CGAP = pd.read_csv(rfile('tc_country_fig3.csv')); LVF = pd.read_csv(rfile('tc_language_fig3.csv'))
LABELS = {'zpr': 'Perceived reliability of information', 'zuse': 'Use intensity', 'zcap_o': 'Other perceived capabilities', 'zsat_g': 'General satisfaction',
          'zcon_o': 'Other concerns (nine items)', 'ars_z': 'Agreement index', 'male': 'Male (ref. female)', 'gender_other': 'Other or undisclosed gender', 'age_z': 'Age (per SD)',
          'master': 'Master’s level (ref. Bachelor)', 'doctoral': 'Doctoral level', 'f_social': 'Social sciences (ref. applied sciences)', 'f_arts': 'Arts and humanities',
          'f_natural': 'Natural and life sciences', 'online': 'Online study (ref. classroom)', 'blended': 'Blended study', 'public': 'Public institution', 'fulltime': 'Full-time student',
          'policy_yes': 'Reported institutional policy: yes (ref. no)', 'policy_dk': 'Reported institutional policy: don’t know', 'paid': 'Uses a paid version (ref. free only)',
          'r_latam': 'Latin America and Caribbean (ref. Europe)', 'r_mena': 'Middle East and North Africa', 'r_asia': 'Asia', 'r_ssa': 'Sub-Saharan Africa',
          'r_other': 'North America and Oceania', 'w2': 'Wave 2 (ref. Wave 1)'}
COVS = ['male', 'gender_other', 'age_z', 'master', 'doctoral', 'f_social', 'f_arts', 'f_natural', 'online', 'blended', 'public', 'fulltime', 'policy_yes', 'policy_dk', 'paid']
REG = ['r_latam', 'r_mena', 'r_asia', 'r_ssa', 'r_other']
def replicated(model_w1, model_w2, k):
    a, b = model_w1[k], model_w2[k]
    return (a['b'] * b['b'] > 0) and a['p'] < .05 and b['p'] < .05
