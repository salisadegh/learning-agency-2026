"""02 - Model selection in the derivation wave and replication in the second wave.
For each k: (a) wave-1 and wave-2 fit statistics and start replication; (b) independent wave-2 solution aligned to the
wave-1 solution (cosine, RMSD per profile); (c) case-level agreement in wave 2 between wave-1 parameters and wave-2
parameters (ARI); (d) multi-group similarity sequence (Morin et al., 2016): configural -> structural (means and
response probabilities equal) -> dispersion (+ variances equal) -> distributional (+ class proportions equal).
usage: python 02_select.py VAR_MODE CAT K_LIST"""
import sys, json, pickle, time, numpy as np, pandas as pd
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import mixlpa as M
from sklearn.metrics import adjusted_rand_score
from config import OUT; O = str(OUT)
var_mode, cat, klist = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')]
A = pd.read_pickle(f'{O}/analysis.pkl'); spec = json.load(open(f'{O}/spec2.json')); CONT = spec['CONT']
W = {w: A[A.wave == w] for w in (1, 2)}
def mk(S, grp=None):
    return M.Data(S[CONT].values, S['cat'].values, grp=grp, C=5) if cat else M.Data(S[CONT + ['z_limitation_aware']].values, grp=grp)
Dw = {w: mk(W[w]) for w in (1, 2)}
AB = pd.concat([W[1], W[2]]); Dmg = mk(AB, grp=(AB.wave.values - 1))
Zmg = [W[1][CONT + ['z_limitation_aware']].values, W[2][CONT + ['z_limitation_aware']].values]
tag = f"equal_cat{cat}" if var_mode == 'equal' else f"class_cat{cat}"
def prof(prm, w):
    return M.profile_vectors(prm, 0, spec['catz'][str(w)]) if cat else prm['mu'][0]
def sub(prm, g):  # extract group g as a single-group parameter set
    return {kk: v[g:g + 1].copy() for kk, v in prm.items()}
def permute(prm, perm):
    return {kk: (v[:, perm] if kk != 'var' or True else v) for kk, v in prm.items()}
res_all = json.load(open(f'{O}/select_{tag}.json')) if __import__('os').path.exists(f'{O}/select_{tag}.json') else {}
for k in klist:
    t = time.time(); r = {}
    S = {w: json.load(open(f'{O}/search_w{w}_{tag}_k{k}.json')) for w in (1, 2)}
    P = {w: pickle.load(open(f'{O}/search_w{w}_{tag}_k{k}.pkl', 'rb'))['best'] for w in (1, 2)}
    r['fit'] = {w: {kk: S[w][kk] for kk in ['ll', 'npar', 'bic', 'abic', 'caic', 'aic', 'entropy', 'min_size', 'sizes', 'avepp', 'rep_within1', 'rep_within10', 'rep_within100', 'n_final', 'nonconverged', 'distinct']} for w in (1, 2)}
    if k == 1:
        res_all[str(k)] = r; continue
    # (b) independent replication: align wave-2 classes to wave-1 classes
    al = M.align(prof(P[1], 1), prof(P[2], 2))
    perm = al['new']  # perm[i] = wave-2 class matched to wave-1 class i
    r['replication'] = dict(cos=al['cos'].tolist(), rmsd=al['rmsd'].tolist(), min_cos=float(al['cos'].min()), max_rmsd=float(al['rmsd'].max()),
                            sizes_w1=S[1]['sizes'], sizes_w2_aligned=[S[2]['sizes'][j] for j in perm])
    # (c) case-level agreement in wave 2 and held-out log-likelihood
    R12, ll12 = M.estep(Dw[2], P[1]); R22, ll22 = M.estep(Dw[2], P[2])
    R21, ll21 = M.estep(Dw[1], P[2])
    r['ari_w2'] = float(adjusted_rand_score(R12[0].argmax(1), R22[0].argmax(1)))
    r['ari_w1'] = float(adjusted_rand_score(M.estep(Dw[1], P[1])[0][0].argmax(1), R21[0].argmax(1)))
    r['heldout_ll_w1params_on_w2'] = float(ll12); r['heldout_ll_w2params_on_w1'] = float(ll21)
    # (d) similarity sequence. Configural = separate fits.
    p2 = {kk: v[:, perm] for kk, v in P[2].items()}
    if var_mode == 'equal':
        p2['var'] = P[2]['var'][:, perm]
    conf_prm = {kk: np.concatenate([P[1][kk], p2[kk]], axis=0) for kk in P[1]}
    ll_conf = S[1]['ll'] + S[2]['ll']; npc = M.n_params(k, Dmg.d, Dmg.C, 2, {}, var_mode)
    seq = {'configural': dict(ll=ll_conf, npar=npc)}
    steps = [('structural', {'mu': True, 'P': True}), ('dispersion', {'mu': True, 'P': True, 'var': True}),
             ('distributional', {'mu': True, 'P': True, 'var': True, 'w': True})]
    prev = conf_prm
    for name, share in steps:
        # start 1: from previous (less constrained) model; start 2: random two-stage search under constraints
        f1 = M.fit(Dmg, prev, share, var_mode)
        sr = M.search(Dmg, k, Zmg, n_init=200, n_final=40, master_seed=7 + k, var_mode=var_mode, share=share)
        f = f1 if f1['ll'] >= sr['best']['ll'] else sr['best']
        npar = M.n_params(k, Dmg.d, Dmg.C, 2, share, var_mode)
        seq[name] = dict(ll=float(f['ll']), npar=int(npar), ll_from_previous=float(f1['ll']), ll_random_best=float(sr['best']['ll']),
                         random_rep10=int((sr['lls'] >= sr['lls'].max() - 10).sum()), random_n=int(len(sr['lls'])))
        prev = f['prm']
        pickle.dump(f['prm'], open(f'{O}/mg_{tag}_k{k}_{name}.pkl', 'wb'))
    n = Dmg.n
    for name, v in seq.items():
        v['bic'] = -2 * v['ll'] + v['npar'] * np.log(n); v['caic'] = -2 * v['ll'] + v['npar'] * (np.log(n) + 1)
        v['abic'] = -2 * v['ll'] + v['npar'] * np.log((n + 2) / 24); v['aic'] = -2 * v['ll'] + 2 * v['npar']
    names = ['configural', 'structural', 'dispersion', 'distributional']
    for a, b in zip(names[:-1], names[1:]):
        seq[b]['supported_vs_' + a] = dict({ic: bool(seq[b][ic] < seq[a][ic]) for ic in ['bic', 'caic', 'abic', 'aic']})
        seq[b]['supported_2of3'] = int(sum(seq[b]['supported_vs_' + a][ic] for ic in ['bic', 'caic', 'abic'])) >= 2
    r['similarity'] = seq
    res_all[str(k)] = r
    json.dump(res_all, open(f'{O}/select_{tag}.json', 'w'), indent=1)
    print(f"k={k}: repl min cos={r['replication']['min_cos']:.3f} max RMSD={r['replication']['max_rmsd']:.3f} ARI_w2={r['ari_w2']:.3f} | "
          + " ".join(f"{nm}:{'Y' if seq[nm].get('supported_2of3') else 'N'}(dBIC={seq[nm]['bic'] - seq[p]['bic']:+.0f})" for p, nm in zip(names[:-1], names[1:]))
          + f" ({time.time() - t:.0f}s)", flush=True)
json.dump(res_all, open(f'{O}/select_{tag}.json', 'w'), indent=1)
