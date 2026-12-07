"""Mixed-measurement latent profile analysis by EM (numpy implementation).

Model. Continuous indicators are class-conditionally independent Gaussians with class-specific means and either
class-invariant variances (var_mode='equal'; the Mplus default for LPA, bounded likelihood) or class-specific
variances (var_mode='class'). A categorical indicator (here the single five-point Limitation Awareness item) has
class-specific response probabilities, which for a single ordinal item is equivalent to class-specific thresholds.
If C == 0 no categorical indicator is used.

Multi-group estimation (Morin, Meyer, Creusier & Bietry, 2016, similarity sequence) is supported: any of the blocks
'mu' (means), 'P' (categorical response probabilities), 'var' (variances) and 'w' (class proportions) can be
constrained equal across groups via the `share` dictionary.

Estimation: EM from random starts; two-stage strategy (many short initial-stage runs, the best of which are iterated
to strict convergence), analogous to Mplus STARTS = n_init n_final.
"""
import numpy as np

LOG2PI = np.log(2 * np.pi)


class Data:
    def __init__(self, Xc, cat=None, grp=None, C=None):
        Xc = np.asarray(Xc, float)
        self.n, self.d = Xc.shape
        grp = np.zeros(self.n, int) if grp is None else np.asarray(grp, int)
        self.G = int(grp.max() + 1)
        self.grp = grp
        self.idx = [np.where(grp == g)[0] for g in range(self.G)]
        self.ng = np.array([len(i) for i in self.idx])
        self.X = [Xc[i] for i in self.idx]
        self.X2 = [x ** 2 for x in self.X]
        if cat is None:
            self.C = 0; self.cat = [None] * self.G; self.O = [None] * self.G
        else:
            cat = np.asarray(cat, int)
            self.C = int(C if C is not None else cat.max() + 1)
            self.cat = [cat[i] for i in self.idx]
            self.O = []
            for c in self.cat:
                O = np.zeros((len(c), self.C)); O[np.arange(len(c)), c] = 1.0; self.O.append(O)


def _lse(A):
    m = A.max(1)
    return m + np.log(np.exp(A - m[:, None]).sum(1))


def logjoint_g(D, prm, g):
    w, mu, var = prm['w'][g], prm['mu'][g], prm['var'][g]
    X, X2 = D.X[g], D.X2[g]
    prec = 1.0 / var
    q = X2 @ prec.T - 2.0 * X @ (mu * prec).T + np.sum(mu ** 2 * prec, axis=1)
    Lg = -0.5 * (q + np.sum(np.log(var), axis=1) + D.d * LOG2PI)
    if D.C:
        Lg = Lg + np.log(np.clip(prm['P'][g], 1e-300, None)).T[D.cat[g]]
    return Lg + np.log(np.clip(w, 1e-300, None))


def estep(D, prm):
    Rs, ll = [], 0.0
    for g in range(D.G):
        Lg = logjoint_g(D, prm, g)
        lse = _lse(Lg)
        Rs.append(np.exp(Lg - lse[:, None])); ll += lse.sum()
    return Rs, ll


def mstep(D, Rs, share=None, var_mode='equal', reg=1e-6):
    share = share or {}
    G, k = D.G, Rs[0].shape[1]
    S0 = np.stack([R.sum(0) for R in Rs])                                  # G x k
    S1 = np.stack([R.T @ X for R, X in zip(Rs, D.X)])                      # G x k x d
    S2 = np.stack([R.T @ X2 for R, X2 in zip(Rs, D.X2)])
    pool = lambda S: np.repeat(S.sum(0, keepdims=True), G, axis=0)
    N = S0 + 1e-300
    w = pool(S0) / D.n if share.get('w') else S0 / D.ng[:, None]
    mu = pool(S1) / pool(N)[:, :, None] if share.get('mu') else S1 / N[:, :, None]
    V = S2 - 2 * mu * S1 + mu ** 2 * S0[:, :, None]                        # within-class SS, G x k x d
    if var_mode == 'equal':                                                # class-invariant variances
        Vc = V.sum(1, keepdims=True); Nc = S0.sum(1)[:, None, None]
        if share.get('var'):
            var = np.repeat(pool(Vc) / pool(Nc), k, axis=1)
        else:
            var = np.repeat(Vc / Nc, k, axis=1)
    else:
        var = pool(V) / pool(N)[:, :, None] if share.get('var') else V / N[:, :, None]
    var = np.maximum(var, 0) + reg
    out = dict(w=w, mu=mu, var=var)
    if D.C:
        SC = np.stack([R.T @ O for R, O in zip(Rs, D.O)])
        P = pool(SC) / pool(N)[:, :, None] if share.get('P') else SC / N[:, :, None]
        P = np.clip(P, 1e-12, None); out['P'] = P / P.sum(2, keepdims=True)
    return out


def fit(D, prm0, share=None, var_mode='equal', max_iter=5000, rtol=1e-8, reg=1e-6, return_R=True):
    prm = {kk: v.copy() for kk, v in prm0.items()}
    ll_old = -np.inf; conv = False; it = 0
    for it in range(1, max_iter + 1):
        Rs, ll = estep(D, prm)
        if it > 1 and ll - ll_old < rtol * abs(ll):
            conv = True; break
        ll_old = ll
        prm = mstep(D, Rs, share, var_mode, reg)
    out = dict(prm=prm, ll=float(ll), iters=it, converged=conv)
    if return_R:
        out['R'] = Rs
    return out


def init_from_partition(D, lab, k, var_mode):
    """lab: list (per group) of hard labels."""
    Rs = []
    for l in lab:
        R = np.full((len(l), k), 0.02 / k); R[np.arange(len(l)), l] += 0.98; Rs.append(R)
    return mstep(D, Rs, {}, var_mode)


def random_partition_start(D, k, rng, Z):
    """Forgy-type start: k random cases as centres in the standardised indicator space (Z: list per group),
    nearest-centre hard partition, then one M-step. Centres are drawn from the pooled data."""
    Zall = np.vstack(Z)
    centres = Zall[rng.choice(len(Zall), size=k, replace=False)]
    labs = []
    for z in Z:
        d2 = (z ** 2).sum(1)[:, None] - 2 * z @ centres.T + (centres ** 2).sum(1)[None, :]
        lab = d2.argmin(1)
        for j in range(k):
            if not (lab == j).any():
                lab[rng.integers(len(lab))] = j
        labs.append(lab)
    return labs


def n_params(k, d, C, G=1, share=None, var_mode='equal'):
    share = share or {}
    blk = lambda size, key: size * (1 if share.get(key) else G)
    nv = d if var_mode == 'equal' else k * d
    return blk(k - 1, 'w') + blk(k * d, 'mu') + blk(nv, 'var') + (blk(k * (C - 1), 'P') if C else 0)


def stats(D, res, k, share=None, var_mode='equal'):
    R = np.vstack(res['R']); n = D.n; ll = res['ll']
    p = n_params(k, D.d, D.C, D.G, share, var_mode)
    cls = R.argmax(1)
    ent = 1 - (-(R * np.log(np.clip(R, 1e-300, None))).sum()) / (n * np.log(k)) if k > 1 else 1.0
    sizes = np.bincount(cls, minlength=k) / n
    avepp = [float(R[cls == j, j].mean()) if (cls == j).any() else float('nan') for j in range(k)]
    return dict(k=k, ll=float(ll), npar=int(p), aic=float(-2 * ll + 2 * p), bic=float(-2 * ll + p * np.log(n)),
                caic=float(-2 * ll + p * (np.log(n) + 1)), abic=float(-2 * ll + p * np.log((n + 2) / 24)),
                entropy=float(ent), sizes=sizes.tolist(), min_size=float(sizes.min()), avepp=avepp,
                post_sizes=R.mean(0).tolist())


def search(D, k, Z, n_init=1000, n_final=200, init_iter=50, master_seed=42, var_mode='equal',
           rtol=1e-8, max_iter=5000, share=None, keep_top=10):
    """Two-stage random-start search. Returns the best solution, the final-stage log-likelihoods and the
    distinct top solutions (parameters) for inspection of local optima."""
    rng = np.random.default_rng(master_seed)
    seeds = rng.integers(0, 2 ** 31 - 1, size=n_init)
    stage1 = []
    for s in seeds:
        r = np.random.default_rng(int(s))
        p0 = init_from_partition(D, random_partition_start(D, k, r, Z), k, var_mode)
        res = fit(D, p0, share, var_mode, max_iter=init_iter, rtol=0.0, return_R=False)
        stage1.append((res['ll'], int(s), res['prm']))
    stage1.sort(key=lambda t: -t[0])
    finals = []
    for ll1, s, prm in stage1[:n_final]:
        res = fit(D, prm, share, var_mode, max_iter=max_iter, rtol=rtol, return_R=False)
        finals.append(dict(ll=res['ll'], seed=s, iters=res['iters'], conv=res['converged'],
                           minvar=float(res['prm']['var'].min()), minw=float(res['prm']['w'].min()), prm=res['prm']))
    finals.sort(key=lambda f: -f['ll'])
    best = fit(D, finals[0]['prm'], share, var_mode, max_iter=max_iter, rtol=rtol)
    lls = np.array([f['ll'] for f in finals])
    # distinct optima (rounded to 1 LL unit)
    distinct, seen = [], []
    for f in finals:
        if all(abs(f['ll'] - s_) > 1.0 for s_ in seen):
            seen.append(f['ll']); distinct.append(f)
        if len(distinct) >= keep_top:
            break
    return dict(best=best, lls=lls, finals_meta=[{kk: v for kk, v in f.items() if kk != 'prm'} for f in finals],
                distinct=distinct, stage1_lls=np.array([t[0] for t in stage1]))


def align(M_ref, M_new):
    """Hungarian alignment of new class profiles to reference profiles, maximising summed cosine similarity.
    Returns dict with ref and new indices of matched pairs, their cosine and RMSD, and the full matrices."""
    from scipy.optimize import linear_sum_assignment
    A = np.asarray(M_ref, float); B = np.asarray(M_new, float)
    cos = (A @ B.T) / (np.linalg.norm(A, axis=1)[:, None] * np.linalg.norm(B, axis=1)[None, :] + 1e-12)
    rmsd = np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).mean(2))
    r, c = linear_sum_assignment(-cos)
    o = np.argsort(r); r, c = r[o], c[o]
    return dict(ref=r, new=c, cos=cos[r, c], rmsd=rmsd[r, c], COS=cos, RMSD=rmsd)


def profile_vectors(prm, g=0, cat_scores=None):
    """Class profile in the z-metric for plotting/alignment: continuous means plus the expected z-score of the
    categorical item (category z-values supplied in cat_scores)."""
    mu = prm['mu'][g]
    if 'P' in prm and cat_scores is not None:
        e = prm['P'][g] @ np.asarray(cat_scores)
        return np.column_stack([mu, e])
    return mu
