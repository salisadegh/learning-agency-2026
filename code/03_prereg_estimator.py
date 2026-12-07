"""03 - The pre-registered estimator, run as registered: scikit-learn GaussianMixture, diagonal covariance with
class-specific variances, k-means initialisation, reg_covar = 1e-4, max_iter = 500, convergence tolerance 1e-6
(the registered value; the earlier implementation inadvertently used the library default of 1e-3), 200 random starts
per k = 2..7, pooled sample, seven z-standardised indicators. Non-converged runs excluded as registered.
Also reports the share of solutions with a class variance < .02 (collapse onto a response category / mass point)."""
import sys, json, time, pickle, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from sklearn.mixture import GaussianMixture
from config import OUT; O = str(OUT)
A = pd.read_pickle(f'{O}/analysis.pkl'); spec = json.load(open(f'{O}/spec2.json'))
IND7 = spec['CONT'][:3] + ['z_limitation_aware'] + spec['CONT'][3:]
X = A[IND7].values; n = len(X)
klist = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [2, 3, 4, 5, 6, 7]
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 200
out = json.load(open(f'{O}/prereg_estimator.json')) if __import__('os').path.exists(f'{O}/prereg_estimator.json') else {}
for k in klist:
    t = time.time(); seeds = np.random.default_rng(42).integers(0, 2 ** 31 - 1, size=NS); rows = []; best = {}
    for s in seeds:
        g = GaussianMixture(k, covariance_type='diag', max_iter=500, reg_covar=1e-4, init_params='kmeans', tol=1e-6, random_state=int(s)).fit(X)
        ll = float(g.score(X) * n); mv = float(g.covariances_.min())
        rows.append(dict(ll=ll, conv=bool(g.converged_), iters=int(g.n_iter_), minvar=mv))
        for key, okf in [('all', True), ('admissible', mv >= .02)]:
            if g.converged_ and okf and (key not in best or ll > best[key][0]):
                best[key] = (ll, g)
    df = pd.DataFrame(rows); cv = df[df.conv]
    res = dict(k=k, n_starts=NS, n_converged=int(df.conv.sum()), median_iters=float(df.iters.median()), share_minvar_lt02=float((cv.minvar < .02).mean()))
    for key in ['all', 'admissible']:
        sub = cv if key == 'all' else cv[cv.minvar >= .02]
        if len(sub) == 0:
            continue
        b = sub.ll.max(); g = best[key][1]; P = g.predict_proba(X); cls = P.argmax(1)
        npar = g._n_parameters()
        res[key] = dict(n=int(len(sub)), best_ll=float(b), within1=int((sub.ll >= b - 1).sum()), within10=int((sub.ll >= b - 10).sum()),
                        within100=int((sub.ll >= b - 100).sum()), bic=float(g.bic(X)), abic=float(-2 * b + npar * np.log((n + 2) / 24)),
                        entropy=float(1 + (P * np.log(np.clip(P, 1e-300, None))).sum() / (n * np.log(k))),
                        sizes=(np.bincount(cls, minlength=k) / n).tolist(), minvar=float(g.covariances_.min()), means=g.means_.tolist(),
                        distinct=pd.Series(np.round(sub.ll)).value_counts().head(6).to_dict())
        pickle.dump(g, open(f'{O}/prereg_k{k}_{key}.pkl', 'wb'))
    out[str(k)] = res
    json.dump(out, open(f'{O}/prereg_estimator.json', 'w'), indent=1, default=str)
    a = res.get('admissible', {}); u = res.get('all', {})
    print(f"k={k}: converged {res['n_converged']}/{NS}, collapsed(minvar<.02) {res['share_minvar_lt02']:.2f} | all: best {u.get('best_ll', 0):.0f} rep10 {u.get('within10')} | "
          f"admissible: best {a.get('best_ll', 0):.0f} rep10 {a.get('within10')}/{a.get('n')} BIC {a.get('bic', 0):.0f} ent {a.get('entropy', 0):.3f} min {min(a.get('sizes', [0])):.3f} ({time.time() - t:.0f}s)", flush=True)
