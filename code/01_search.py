"""01 - Two-stage random-start search for k = 1..K in a given sample.
usage: python 01_search.py SAMPLE VAR_MODE CAT K_LIST [N_INIT N_FINAL]
SAMPLE: w1 | w2 | pooled ; VAR_MODE: equal | class ; CAT: 1 = Limitation Awareness categorical, 0 = Gaussian"""
import sys, json, time, pickle, numpy as np, pandas as pd
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import mixlpa as M
sample, var_mode, cat, klist = sys.argv[1], sys.argv[2], int(sys.argv[3]), [int(x) for x in sys.argv[4].split(',')]
n_init = int(sys.argv[5]) if len(sys.argv) > 5 else 1000; n_final = int(sys.argv[6]) if len(sys.argv) > 6 else 200
A = pd.read_pickle(str(__import__('config').OUT) + '/analysis.pkl'); spec = json.load(open(str(__import__('config').OUT) + '/spec2.json'))
CONT = spec['CONT']
S = A if sample == 'pooled' else A[A.wave == (1 if sample == 'w1' else 2)]
if cat:
    D = M.Data(S[CONT].values, S['cat'].values, C=5)
else:
    D = M.Data(S[CONT + ['z_limitation_aware']].values)
Z = [S[CONT + ['z_limitation_aware']].values]
tag = f"{sample}_{var_mode}_cat{cat}"
for k in klist:
    t = time.time()
    if k == 1:
        p0 = M.init_from_partition(D, [np.zeros(D.n, int)], 1, var_mode)
        best = M.fit(D, p0, var_mode=var_mode); out = dict(best=best, lls=np.array([best['ll']]), finals_meta=[], distinct=[])
    else:
        out = M.search(D, k, Z, n_init=n_init, n_final=n_final, master_seed=42 + k, var_mode=var_mode)
    st = M.stats(D, out['best'], k, var_mode=var_mode)
    lls = out['lls']; b = lls.max()
    st.update(sample=sample, var_mode=var_mode, cat=cat, n=D.n, n_init=n_init, n_final=len(lls),
              rep_within1=int((lls >= b - 1).sum()), rep_within10=int((lls >= b - 10).sum()), rep_within100=int((lls >= b - 100).sum()),
              nonconverged=int(sum(not f['conv'] for f in out['finals_meta'])),
              best_minvar=float(out['best']['prm']['var'].min()), best_iters=out['best']['iters'],
              distinct=[dict(ll=f['ll'], count=int((np.abs(lls - f['ll']) <= 1).sum()), minw=f['minw']) for f in out['distinct']],
              secs=round(time.time() - t, 1))
    json.dump(st, open(f'{O}/search_{tag}_k{k}.json', 'w'), indent=1)
    pickle.dump(dict(best=out['best']['prm'], distinct=[f['prm'] for f in out['distinct']]), open(f'{O}/search_{tag}_k{k}.pkl', 'wb'))
    print(f"{tag} k={k}: LL={st['ll']:.1f} BIC={st['bic']:.0f} aBIC={st['abic']:.0f} ent={st['entropy']:.3f} min={st['min_size']:.3f} "
          f"rep10={st['rep_within10']}/{st['n_final']} rep1={st['rep_within1']} nonconv={st['nonconverged']} ({st['secs']}s)", flush=True)
