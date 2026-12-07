"""10 - Diagnostic: does sklearn's default convergence tolerance (tol=1e-3 on mean LL per case, i.e. ~28 LL units at n=27,915)
deflate the share of random starts that reach the best log-likelihood?"""
import sys, json, time, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from sklearn.mixture import GaussianMixture
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from config import OUT
L=pd.read_pickle(OUT/'analysis.pkl'); spec=json.load(open(OUT/'spec.json'))
X=L[spec['IND7']].values; n=len(X)
k=int(sys.argv[1]); NS=int(sys.argv[2]); tol=float(sys.argv[3])
rng=np.random.default_rng(42); seeds=rng.integers(0,2**31-1,size=NS)
res=[]; t=time.time()
for s in seeds:
    gm=GaussianMixture(k,covariance_type='diag',init_params='kmeans',random_state=int(s),reg_covar=1e-4,tol=tol,max_iter=20000).fit(X)
    res.append(dict(seed=int(s),ll=float(gm.score(X)*n),minvar=float(gm.covariances_.min()),iters=int(gm.n_iter_),conv=bool(gm.converged_)))
df=pd.DataFrame(res); adm=df[df.minvar>=.02]
best=adm.ll.max()
print(f"k={k} NS={NS} tol={tol} time={time.time()-t:.0f}s  admissible={len(adm)}  median iters={df.iters.median():.0f} max iters={df.iters.max()}")
for d in [1,10,100]: print(f"  within {d}: {(adm.ll>=best-d).sum()} / {len(adm)}")
print("  best LL", round(best,1)); print(adm.ll.round(0).value_counts().head(10))
df.to_csv(OUT/f't0_k{k}_tol{tol}.csv',index=False)
