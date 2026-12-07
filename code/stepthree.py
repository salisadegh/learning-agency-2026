"""Bias-adjusted three-step methods for auxiliary variables in mixture models.
BCH distal-outcome means (Bolck, Croon & Hagenaars, 2004; Bakk & Vermunt, 2016) and ML three-step multinomial
logistic regression for covariates (Vermunt, 2010), both with cluster-robust (sandwich) standard errors."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp


def class_error_matrix(R):
    """D[j, s] = P(assigned to s | true class j), estimated from posterior probabilities R (n x k)."""
    s = R.argmax(1); k = R.shape[1]
    D = np.zeros((k, k))
    for c in range(k):
        D[:, c] = R[s == c].sum(0)
    return D / R.sum(0)[:, None], s


def bch_weights(R):
    D, s = class_error_matrix(R)
    A = np.linalg.inv(D)
    return A[s, :], D, s           # n x k weights


def bch_means(y, W, clusters=None):
    """BCH-weighted class means of y with cluster-robust covariance; returns means, cov, class proportions,
    pooled within-class SD, eta^2 and the Wald omnibus test of equal means."""
    ok = ~np.isnan(y); y = y[ok]; W = W[ok]; cl = None if clusters is None else np.asarray(clusters)[ok]
    S = W.sum(0); m = (W * y[:, None]).sum(0) / S
    psi = W * (y[:, None] - m[None, :]) / S[None, :]                      # influence functions, n x k
    if cl is None:
        V = psi.T @ psi
    else:
        u, inv = np.unique(cl, return_inverse=True)
        G = np.zeros((len(u), W.shape[1])); np.add.at(G, inv, psi)
        V = G.T @ G * (len(u) / (len(u) - 1))
    n = len(y); pi = S / n
    within = float((W * (y[:, None] - m[None, :]) ** 2).sum() / n)
    sd_w = np.sqrt(max(within, 1e-12))
    eta2 = float((pi * (m - y.mean()) ** 2).sum() / y.var())
    k = len(m); C = np.zeros((k - 1, k)); C[:, 0] = 1; C[np.arange(k - 1), np.arange(1, k)] = -1
    d = C @ m; wald = float(d @ np.linalg.solve(C @ V @ C.T, d))
    from scipy.stats import chi2
    return dict(means=m.tolist(), se=np.sqrt(np.diag(V)).tolist(), cov=V.tolist(), pi=pi.tolist(), sd_within=float(sd_w),
                eta2=eta2, wald=wald, df=k - 1, p=float(chi2.sf(wald, k - 1)), n=int(n))


def pairwise(res, a, b):
    m = np.array(res['means']); V = np.array(res['cov'])
    diff = m[a] - m[b]; se = np.sqrt(V[a, a] + V[b, b] - 2 * V[a, b])
    from scipy.stats import norm
    return dict(diff=float(diff), se=float(se), z=float(diff / se), p=float(2 * norm.sf(abs(diff / se))),
                d=float(diff / res['sd_within']), lo=float(diff - 1.96 * se), hi=float(diff + 1.96 * se))


def ml3step(Z, s, D, ref=0, clusters=None, maxiter=2000):
    """ML three-step multinomial logit. Z: n x q covariates (constant added here); s: modal assignment;
    D: classification error matrix. Returns coefficients (k x q+1, ref row zero), cluster-robust SE, loglik."""
    n, q = Z.shape; k = D.shape[0]
    X = np.column_stack([np.ones(n), Z]); p = X.shape[1]
    others = [j for j in range(k) if j != ref]
    logDs = np.log(np.clip(D[:, s].T, 1e-300, None))                      # n x k : log P(s_i | class j)
    def unpack(theta):
        B = np.zeros((k, p)); B[others] = theta.reshape(k - 1, p); return B
    def nll_grad(theta, per_case=False):
        B = unpack(theta); eta = X @ B.T
        lp = eta - logsumexp(eta, axis=1, keepdims=True)                  # log pi_ij
        a = lp + logDs; la = logsumexp(a, axis=1)
        r = np.exp(a - la[:, None]); pi = np.exp(lp)
        G = (r - pi)[:, others]                                           # n x (k-1)
        if per_case:
            return (G[:, :, None] * X[:, None, :]).reshape(n, -1)
        return -la.sum(), -(G.T @ X).ravel()
    th0 = np.zeros((k - 1) * p)
    opt = minimize(lambda t: nll_grad(t), th0, jac=True, method='L-BFGS-B', options=dict(maxiter=maxiter, gtol=1e-8))
    th = opt.x
    # numerical Hessian from analytic gradient
    eps = 1e-5; H = np.zeros((len(th), len(th)))
    g0 = nll_grad(th)[1]
    for j in range(len(th)):
        t = th.copy(); t[j] += eps; H[:, j] = (nll_grad(t)[1] - g0) / eps
    H = (H + H.T) / 2; Hinv = np.linalg.inv(H)
    sc = nll_grad(th, per_case=True)
    if clusters is None:
        Bm = sc.T @ sc; ncl = n
    else:
        u, inv = np.unique(clusters, return_inverse=True); ncl = len(u)
        Gc = np.zeros((ncl, sc.shape[1])); np.add.at(Gc, inv, sc); Bm = Gc.T @ Gc * (ncl / (ncl - 1))
    V = Hinv @ Bm @ Hinv; Vn = Hinv
    return dict(coef=unpack(th), se=unpack(np.sqrt(np.diag(V))), se_naive=unpack(np.sqrt(np.diag(Vn))),
                ll=float(-opt.fun), converged=bool(opt.success), n=int(n), n_clusters=int(ncl), others=others, V=V)
