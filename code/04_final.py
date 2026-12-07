"""04 - Final model for the selected k: pooled two-stage search (used if distributional similarity holds), alignment to
the Wave-1 derivation solution, posterior probabilities, classification diagnostics and profile descriptions.
usage: python 04_final.py K"""
import sys, json, pickle, numpy as np, pandas as pd
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import mixlpa as M
from config import OUT; O = str(OUT); k = int(sys.argv[1]); tag = 'equal_cat1'
A = pd.read_pickle(f'{O}/analysis.pkl'); spec = json.load(open(f'{O}/spec2.json')); CONT = spec['CONT']
D = M.Data(A[CONT].values, A['cat'].values, C=5); Z = [A[CONT + ['z_limitation_aware']].values]
sr = M.search(D, k, Z, n_init=1000, n_final=200, master_seed=4242 + k, var_mode='equal')
best = sr['best']; st = M.stats(D, best, k)
lls = sr['lls']; st.update(rep_within1=int((lls >= lls.max() - 1).sum()), rep_within10=int((lls >= lls.max() - 10).sum()), n_final=len(lls))
# align pooled classes to the Wave-1 derivation solution
p1 = pickle.load(open(f'{O}/search_w1_{tag}_k{k}.pkl', 'rb'))['best']
al = M.align(M.profile_vectors(p1, 0, spec['catz']['1']), M.profile_vectors(best['prm'], 0, spec['catz']['pooled']))
perm = al['new']
prm = {kk: v[:, perm] for kk, v in best['prm'].items()}
R = best['R'][0][:, perm]; cls = R.argmax(1)
# classification diagnostics
avepp = [float(R[cls == j, j].mean()) for j in range(k)]
Dm = np.zeros((k, k))
for s in range(k):
    Dm[:, s] = R[cls == s].sum(0)
Dm = Dm / R.sum(0)[:, None]
prof = M.profile_vectors(prm, 0, spec['catz']['pooled'])
raw = {}
for c in ['use_intensity', 'cap_perceived', 'trust_positive', 'ethics_awareness', 'emo_positive', 'emo_negative']:
    raw[c] = [float(np.average(A[c].values, weights=R[:, j])) for j in range(k)]
raw['Q22e_agree'] = prm['P'][0][:, 3:].sum(1).tolist(); raw['Q22e_disagree'] = prm['P'][0][:, :2].sum(1).tolist()
raw['Q22e_probs'] = prm['P'][0].tolist()
sizes_wave = {w: R[A.wave.values == w].mean(0).tolist() for w in (1, 2)}
modal_wave = {w: (np.bincount(cls[A.wave.values == w], minlength=k) / (A.wave.values == w).sum()).tolist() for w in (1, 2)}
out = dict(k=k, stats=st, align_to_w1=dict(cos=al['cos'].tolist(), rmsd=al['rmsd'].tolist()), avepp=avepp, class_error=Dm.tolist(),
           profile_z=prof.tolist(), raw_means=raw, post_sizes=R.mean(0).tolist(), modal_sizes=(np.bincount(cls, minlength=k) / len(cls)).tolist(),
           sizes_by_wave_posterior=sizes_wave, sizes_by_wave_modal=modal_wave, uncert_mean=float((1 - R.max(1)).mean()),
           share_maxpost_ge_80=float((R.max(1) >= .8).mean()), distinct_optima=[dict(ll=f['ll'], minw=f['minw']) for f in sr['distinct']])
json.dump(out, open(f'{O}/final_k{k}.json', 'w'), indent=1)
pickle.dump(dict(prm=prm, R=R, cls=cls, index=A.index.values), open(f'{O}/final_k{k}.pkl', 'wb'))
print(json.dumps({kk: out[kk] for kk in ['stats', 'align_to_w1', 'avepp', 'post_sizes', 'sizes_by_wave_posterior']}, indent=0)[:2500])
