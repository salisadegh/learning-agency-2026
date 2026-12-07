"""Small multilevel-model helpers used by 12_trust_caution.py (NumPy/SciPy only).

ri_lmm    random-intercept linear mixed model, profile REML (exact GLS transformation for one random intercept);
          returns model-based and cluster-robust standard errors
ri_logit  random-intercept logistic model, maximum likelihood with adaptive Gauss-Hermite quadrature
cl_mean   mean of a variable with a cluster-robust standard error
cl_ols    OLS with cluster-robust (CR1) standard errors
"""
import numpy as np
from scipy import optimize, special, stats


def _groups(groups):
    codes, inv = np.unique(np.asarray(groups).astype(str), return_inverse=True)
    return inv, len(codes), np.bincount(inv).astype(float)


def ri_lmm(y, X, groups, names=None):
    y = np.asarray(y, float); X = np.asarray(X, float); g, J, nj = _groups(groups); n, p = X.shape
    ybar = np.bincount(g, weights=y) / nj
    Xbar = np.column_stack([np.bincount(g, weights=X[:, k]) / nj for k in range(p)])

    def trans(lam):
        th = 1 - 1 / np.sqrt(1 + nj * lam)
        return y - th[g] * ybar[g], X - th[g][:, None] * Xbar[g]

    def crit(loglam):
        lam = np.exp(loglam); ys, Xs = trans(lam); XtX = Xs.T @ Xs
        b = np.linalg.solve(XtX, Xs.T @ ys); rss = ((ys - Xs @ b) ** 2).sum()
        return 0.5 * ((n - p) * np.log(rss / (n - p)) + np.log1p(nj * lam).sum() + np.linalg.slogdet(XtX)[1])

    grid = np.linspace(-14, 4, 73); vals = [crit(v) for v in grid]; i = int(np.argmin(vals))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    res = optimize.minimize_scalar(crit, bounds=(lo, hi), method='bounded', options={'xatol': 1e-10})
    lam = float(np.exp(res.x)); ys, Xs = trans(lam); XtX = Xs.T @ Xs
    b = np.linalg.solve(XtX, Xs.T @ ys); rss = ((ys - Xs @ b) ** 2).sum(); s2 = rss / (n - p)
    XtXi = np.linalg.inv(XtX); cov = s2 * XtXi; se = np.sqrt(np.diag(cov)); zval = b / se
    # cluster-robust (sandwich) standard errors of the GLS estimator: robust to within-group dependence beyond the
    # random intercept (e.g. coefficients that vary between groups); CR1 small-sample factor
    e = ys - Xs @ b; S = np.column_stack([np.bincount(g, weights=Xs[:, k] * e, minlength=J) for k in range(p)])
    covr = XtXi @ (S.T @ S) @ XtXi * (J / (J - 1)); ser = np.sqrt(np.diag(covr))
    fixed = X @ b
    out = dict(coef=b, se=se, p=2 * stats.norm.sf(np.abs(zval)), cov=cov, se_cluster=ser, p_cluster=2 * stats.t.sf(np.abs(b / ser), J - 1), cov_cluster=covr,
               sigma2_e=float(s2), sigma2_u=float(lam * s2),
               icc=float(lam / (1 + lam)), n=int(n), n_groups=int(J), reml=float(-res.fun),
               r2_marginal=float(fixed.var() / (fixed.var() + lam * s2 + s2)))
    if names is not None: out['names'] = list(names)
    return out


def ri_logit(y, X, groups, nq=15, names=None):
    y = np.asarray(y, float); X = np.asarray(X, float); g, J, nj = _groups(groups); n, p = X.shape
    xk, wk = np.polynomial.hermite.hermgauss(nq)

    def modes(eta0, sig):
        u = np.zeros(J)
        for _ in range(100):
            pr = special.expit(eta0 + u[g])
            grad = np.bincount(g, weights=y - pr, minlength=J) - u / sig ** 2
            hess = -np.bincount(g, weights=pr * (1 - pr), minlength=J) - 1 / sig ** 2
            step = grad / hess; u = u - step
            if np.abs(step).max() < 1e-10: break
        pr = special.expit(eta0 + u[g])
        return u, 1 / np.sqrt(np.bincount(g, weights=pr * (1 - pr), minlength=J) + 1 / sig ** 2)

    def nll(theta):
        b = theta[:p]; sig = np.exp(theta[p]); eta0 = X @ b; u, s = modes(eta0, sig)
        terms = np.empty((J, nq))
        for k in range(nq):
            uk = u + np.sqrt(2) * s * xk[k]; eta = eta0 + uk[g]
            terms[:, k] = np.log(wk[k]) + xk[k] ** 2 + np.bincount(g, weights=y * eta - np.logaddexp(0, eta), minlength=J) - uk ** 2 / (2 * sig ** 2)
        m = terms.max(1)
        lj = m + np.log(np.exp(terms - m[:, None]).sum(1)) + np.log(np.sqrt(2) * s) - np.log(sig) - 0.5 * np.log(2 * np.pi)
        return -lj.sum()

    # start: ordinary logit by IRLS
    b = np.zeros(p)
    for _ in range(50):
        pr = special.expit(X @ b); W = pr * (1 - pr)
        step = np.linalg.solve(X.T @ (X * W[:, None]), X.T @ (y - pr)); b = b + step
        if np.abs(step).max() < 1e-10: break
    th0 = np.r_[b, np.log(0.3)]
    res = optimize.minimize(nll, th0, method='L-BFGS-B', bounds=[(None, None)] * p + [(-7, 3)],
                            options=dict(maxiter=2000, maxfun=200000, ftol=1e-13, gtol=1e-7))
    th = res.x; k = p + 1; h = 1e-4 * np.maximum(1, np.abs(th)); H = np.zeros((k, k)); f0 = nll(th)
    for i in range(k):
        for j in range(i, k):
            if i == j:
                e = np.zeros(k); e[i] = h[i]
                H[i, i] = (nll(th + e) - 2 * f0 + nll(th - e)) / h[i] ** 2
            else:
                ei = np.zeros(k); ei[i] = h[i]; ej = np.zeros(k); ej[j] = h[j]
                H[i, j] = H[j, i] = (nll(th + ei + ej) - nll(th + ei - ej) - nll(th - ei + ej) + nll(th - ei - ej)) / (4 * h[i] * h[j])
    boundary = bool(th[p] < -6.5)
    if boundary:   # no between-group variance: standard errors from the fixed part only
        cov = np.full((k, k), np.nan); cov[:p, :p] = np.linalg.inv(H[:p, :p])
    else:
        cov = np.linalg.inv(H)
    se = np.sqrt(np.diag(cov)[:p]); zval = th[:p] / se; sig = float(np.exp(th[p]))
    out = dict(coef=th[:p], se=se, p=2 * stats.norm.sf(np.abs(zval)), cov=cov[:p, :p], sigma_u=sig, se_log_sigma=float(np.sqrt(cov[p, p])) if not boundary else None,
               icc=float(sig ** 2 / (sig ** 2 + np.pi ** 2 / 3)), n=int(n), n_groups=int(J), ll=float(-res.fun), converged=bool(res.success), boundary=boundary,
               ll_logit=float(-_nll_logit(b, X, y)))
    if names is not None: out['names'] = list(names)
    return out


def _nll_logit(b, X, y):
    eta = X @ b
    return -(y * eta - np.logaddexp(0, eta)).sum()


def cl_ols(y, X, clusters):
    y = np.asarray(y, float); X = np.asarray(X, float); g, J, _ = _groups(clusters); n, p = X.shape
    XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; e = y - X @ b
    S = np.zeros((J, p))
    for k in range(p): S[:, k] = np.bincount(g, weights=X[:, k] * e, minlength=J)
    meat = S.T @ S * (J / (J - 1)) * ((n - 1) / (n - p))
    cov = XtXi @ meat @ XtXi; se = np.sqrt(np.diag(cov))
    return dict(coef=b, se=se, p=2 * stats.t.sf(np.abs(b / se), J - 1), n=int(n), n_clusters=int(J), df=int(J - 1))


def cl_mean(x, clusters):
    x = np.asarray(x, float); r = cl_ols(x, np.ones((len(x), 1)), clusters)
    t = stats.t.ppf(.975, r['df']); m = float(r['coef'][0]); s = float(r['se'][0])
    return dict(est=m, se=s, lo=m - t * s, hi=m + t * s, n=int(len(x)))


def fe_ols(y, X, fe, clusters):
    """OLS with one set of fixed effects (within transformation) and cluster-robust standard errors."""
    y = np.asarray(y, float); X = np.asarray(X, float); f, F, nf = _groups(fe); g, J, _ = _groups(clusters); n, p = X.shape
    yd = y - (np.bincount(f, weights=y) / nf)[f]
    Xd = X - np.column_stack([np.bincount(f, weights=X[:, k]) / nf for k in range(p)])[f]
    XtXi = np.linalg.pinv(Xd.T @ Xd); b = XtXi @ Xd.T @ yd; e = yd - Xd @ b
    S = np.column_stack([np.bincount(g, weights=Xd[:, k] * e, minlength=J) for k in range(p)])
    cov = XtXi @ (S.T @ S) @ XtXi * (J / (J - 1)) * ((n - 1) / (n - p - F)); se = np.sqrt(np.diag(cov))
    return dict(coef=b, se=se, p=2 * stats.t.sf(np.abs(b / se), J - 1), n=int(n), n_clusters=int(J), n_fe=int(F), df=int(J - 1), cov=cov)
