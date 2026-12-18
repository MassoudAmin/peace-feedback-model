"""
observer_lib.py - shared pieces for the scripts on Chapters 19 and 20 and Appendix C.

Data layout and model formulas follow code/state_estimators.py of the replication package
(https://github.com/MassoudAmin/peace-feedback-model), and the second independent rerun for the
vintage treatment of the real-time record.  Nothing here reads a file by itself except load().

Real-time record:  R[c, y, t] = deaths of country c in year y in the record as it stood at the end of
year t (pairs with first25 <= t only).  rec(t) gives the whole history as it stood at the end of year t.
"""
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

YEARS = np.arange(1991, 2025)
WIN = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2024)]
THR25 = np.log(26.0)          # onset: complete count >= 25  <=>  log(1 + N) >= log 26
TAU25 = np.log(25.0)          # a count of at most 24      <=>  log(1 + N) <= log 25
SOFT = 0.5
TH0 = np.array([-2.0, -1.0, 1.0, -0.3, -0.3, 1.5, 0.5, 0.0])


class Data:
    pass


def load(root, npz):
    d = Data()
    p = pd.read_csv(f'{root}/panels/panel2.csv').sort_values(['country', 'year']).reset_index(drop=True)
    d.countries = sorted(p.country.unique()); d.C = len(d.countries); d.T = len(YEARS)
    ci = {c: i for i, c in enumerate(d.countries)}; d.ci = ci
    def grid(col):
        g = np.full((d.C, d.T), np.nan)
        g[p.country.map(ci).values, (p.year - 1991).values] = p[col].astype(float).values
        return g
    d.grid = grid
    d.Ypub = grid('ldeaths'); d.Y0pub = grid('ldeaths_prev')[:, 0]
    d.ON = grid('onset')
    X = np.stack([grid(c) for c in ['since46', 'ever46', 'v2x_rule', 'v2x_polyarchy']], axis=2)
    X[:, :, 0] = np.log1p(X[:, :, 0]); X[:, :, 1] = np.log1p(X[:, :, 1])
    d.Xraw = X; d.since46 = grid('since46'); d.ever46 = grid('ever46')
    Z = np.load(npz, allow_pickle=False)
    assert list(Z['countries']) == d.countries and list(Z['years']) == list(range(1990, 2025))
    d.N = Z['N']; d.R = Z['R']; d.M = Z['M']; d.EST = Z['EST']
    assert np.allclose(np.log1p(d.N[:, 1:]), d.Ypub) and np.allclose(np.log1p(d.N[:, 0]), d.Y0pub)
    return d


def standardize(d, TR):
    med = np.nanmedian(d.Xraw[:, TR, :].reshape(-1, 4), axis=0)
    Xi = np.where(np.isnan(d.Xraw), med, d.Xraw)
    mu_s, sd_s = Xi[:, TR, :].reshape(-1, 4).mean(0), Xi[:, TR, :].reshape(-1, 4).std(0)
    return (Xi - mu_s) / sd_s


def rec(d, t_year, published=False):
    """History as it stood at the end of t_year: (C x T array for 1991.., vector for 1990). Columns after t_year are not to be used."""
    if published:
        return d.Ypub, d.Y0pub
    k = t_year - 1990
    return np.log1p(d.R[:, 1:, k].astype(float)), np.log1p(d.R[:, 0, k].astype(float))


def diag_inputs(d, published=False, lagk=0):
    """Logistic inputs for row (c, t) as known at the end of year t - lagk:
       y[t - lagk] and y[t - lagk - 1], both read from the record of vintage t - lagk."""
    C, T = d.C, d.T
    Yt = np.zeros((C, T)); Yl = np.zeros((C, T))
    for ti in range(T):
        s = 1991 + ti - lagk                      # forecast origin
        if s < 1991:
            Yt[:, ti] = np.nan; Yl[:, ti] = np.nan; continue
        k = s - 1990
        if published:
            Yt[:, ti] = np.log1p(d.N[:, k]); Yl[:, ti] = np.log1p(d.N[:, k - 1])
        else:
            Yt[:, ti] = np.log1p(d.R[:, k, k]); Yl[:, ti] = np.log1p(d.R[:, k - 1, k])
    return Yt, Yl


# ------------------------------------------------------------------ package formulas (copied)
def softplus(z): return SOFT * np.logaddexp(0, z / SOFT)
def sigmoid(z): return 1 / (1 + np.exp(-z / SOFT))
def unpack(th):
    a0, a, phi = th[0], th[1:5], 1 / (1 + np.exp(-th[5]))
    return a0, a, phi, np.exp(th[6]), np.exp(th[7])


def ekf_negll(th, Xs, Yobs, y0, TR):
    """The package's quasi-likelihood: extended filter for the state, censored-at-zero likelihood."""
    C, T = Yobs.shape
    a0, a, phi, q, r = unpack(th); mu = a0 + Xs @ a
    zf = np.where(y0 > 0, y0, mu[:, 0] - 1.0); Pf = np.full(C, 1.0); tot = 0.0
    for t in range(T):
        if not TR[t]: break
        mprev = mu[:, t - 1] if t > 0 else mu[:, 0]
        zp, Pp = mprev + phi * (zf - mprev), phi ** 2 * Pf + q
        y = Yobs[:, t]; S = Pp + r
        tot += np.where(y > 0, norm.logpdf(y, zp, np.sqrt(S)), norm.logcdf(-zp / np.sqrt(S))).sum()
        H = sigmoid(zp); Se = H * Pp * H + r; K = Pp * H / Se
        zf = zp + K * (y - softplus(zp)); Pf = (1 - K * H) * Pp
    return -tot


def fit_package(Xs, Yobs, y0, TR):
    return minimize(lambda th: ekf_negll(th, Xs, Yobs, y0, TR), TH0, method='L-BFGS-B').x


def package_filter(th, Xs, Yobs, y0, kind, upto):
    """Package update ('kf' linear, 'tkf' Tobit with floor 0). Returns filtered mean and variance at index upto, and mu."""
    C = Yobs.shape[0]
    a0_, a_, phi_, q_, r_ = unpack(th); mu = a0_ + Xs @ a_
    zf = np.where(y0 > 0, y0, mu[:, 0] - 1.0); Pf = np.full(C, 1.0)
    for t in range(upto + 1):
        mprev = mu[:, t - 1] if t > 0 else mu[:, 0]; y = Yobs[:, t]
        zp, Pp = mprev + phi_ * (zf - mprev), phi_ ** 2 * Pf + q_; S = Pp + r_
        if kind == 'kf':
            K = Pp / S; zf = zp + K * (y - zp); Pf = (1 - K) * Pp
        else:
            sd = np.sqrt(S); pr = norm.cdf(zp / sd); ey = zp * pr + sd * norm.pdf(zp / sd)
            vy = np.maximum((zp ** 2 + S) * pr + zp * sd * norm.pdf(zp / sd) - ey ** 2, 1e-6)
            K = Pp * pr / vy; zf = zp + K * (y - ey); Pf = np.maximum(Pp - K * vy * K, 1e-6)
    return zf, Pf, mu


def p_onset(th, zf, Pf, mu_t, h=1):
    """P(log(1 + N[t+h]) >= log 26) from the filtered state at t; h-step forecast of the AR(1) state."""
    _, _, phi, q, r = unpack(th)
    zn = mu_t + phi ** h * (zf - mu_t)
    Sn = phi ** (2 * h) * Pf + q * sum(phi ** (2 * j) for j in range(h)) + r
    return 1 - norm.cdf((THR25 - zn) / np.sqrt(Sn))


# ------------------------------------------------------------------ Proposition 19.1(c): interval-censored update
def trunc_moments(m, s, a, b):
    """Normalising mass Z, mean and variance of N(m, s^2) truncated to [a, b] (a may be -inf, b may be +inf)."""
    al = (a - m) / s; be = (b - m) / s
    upper = al > 0
    Z = np.where(upper, norm.sf(al) - norm.sf(be), norm.cdf(be) - norm.cdf(al))
    Z = np.maximum(Z, 1e-300)
    pa = np.where(np.isfinite(al), norm.pdf(al), 0.0); pb = np.where(np.isfinite(be), norm.pdf(be), 0.0)
    apa = np.where(np.isfinite(al), al, 0.0) * pa; bpb = np.where(np.isfinite(be), be, 0.0) * pb
    mean = m + s * (pa - pb) / Z
    var = s ** 2 * (1 + (apa - bpb) / Z - ((pa - pb) / Z) ** 2)
    mean = np.clip(mean, a, b); var = np.clip(var, 1e-9, s ** 2)
    return Z, mean, var


def reading_sets(y, model, est=None):
    """What a recorded value y = log(1 + R) says about the latent reading e (log(1 + complete count), uncut).
       Returns (exact mask, a, b) for the hard models.
         I0    zero -> e <= 0;        positive -> exact                         (the package's reading)
         I25   zero -> e <= log 25;   positive -> exact                         (Proposition 19.1(b), counts of included pairs exact)
         I25b  zero -> e <= log 25;   positive R -> log(1+R) <= e <= log(25+R)  (the whole interval of Proposition 19.1(b))
         Ist   zero -> e <= log 25 where no pair located in the country has been included yet, e <= 0 where one has;
               positive -> exact                                                (status-aware reading; added after the first results)
    """
    zero = y <= 0
    if model == 'I0':
        return ~zero, np.full_like(y, -np.inf), np.where(zero, 0.0, y)
    if model == 'I25':
        return ~zero, np.full_like(y, -np.inf), np.where(zero, TAU25, y)
    if model == 'I25b':
        a = np.where(zero, -np.inf, y); b = np.where(zero, TAU25, np.log(np.exp(y) + 24.0))
        return np.zeros_like(zero), a, b
    if model == 'Ist':
        return ~zero, np.full_like(y, -np.inf), np.where(zero, np.where(est, 0.0, TAU25), y)
    raise ValueError(model)


def ic_step(zp, Pp, r, y, model, pi=None, est=None):
    """One measurement update. Returns filtered mean, variance and the log-likelihood of the reading."""
    S = Pp + r; sd = np.sqrt(S); K = Pp / S
    if model == 'Ipi':                               # soft: P(record shows zero | e) = 1 for e <= 0, pi for 0 < e <= log 25
        zero = y <= 0
        Z0, m0, v0 = trunc_moments(zp, sd, np.full_like(zp, -np.inf), np.zeros_like(zp))
        Z1, m1, v1 = trunc_moments(zp, sd, np.zeros_like(zp), np.full_like(zp, TAU25))
        w0 = Z0; w1 = pi * Z1; W = np.maximum(w0 + w1, 1e-300)
        eb = (w0 * m0 + w1 * m1) / W
        vb = (w0 * (v0 + m0 ** 2) + w1 * (v1 + m1 ** 2)) / W - eb ** 2
        ll0 = np.log(W)
        ebar = np.where(zero, eb, y); vbar = np.where(zero, np.maximum(vb, 1e-9), 0.0)
        # a positive reading means the pair is included: density of e at y (the factor 1 - pi for small counts is a constant in the state)
        ll = np.where(zero, ll0, norm.logpdf(y, zp, sd))
    else:
        exact, a, b = reading_sets(y, model, est)
        Z, eb, vb = trunc_moments(zp, sd, a, b)
        ebar = np.where(exact, y, eb); vbar = np.where(exact, 0.0, vb)
        ll = np.where(exact, norm.logpdf(y, zp, sd), np.log(Z))
    zf = zp + K * (ebar - zp)
    Pf = Pp - K * Pp + K ** 2 * vbar
    return zf, np.maximum(Pf, 1e-9), ll


def ic_filter(th, Xs, Yobs, y0, model, upto, pi=None, TR=None, est=None):
    """Interval-censored filter over years 0..upto. Returns filtered mean, variance at upto, mu, and the log-likelihood summed over TR."""
    C = Yobs.shape[0]
    a0_, a_, phi_, q_, r_ = unpack(th); mu = a0_ + Xs @ a_
    zf = np.where(y0 > 0, y0, mu[:, 0] - 1.0); Pf = np.full(C, 1.0); tot = 0.0
    for t in range(upto + 1):
        mprev = mu[:, t - 1] if t > 0 else mu[:, 0]
        zp, Pp = mprev + phi_ * (zf - mprev), phi_ ** 2 * Pf + q_
        zf, Pf, ll = ic_step(zp, Pp, r_, Yobs[:, t], model, pi, est)
        if TR is not None and TR[t]: tot += ll.sum()
    return zf, Pf, mu, tot


def fit_ic(Xs, Yobs, y0, TR, model, pi=None, start=None, est=None):
    last = int(np.where(TR)[0].max())
    f = lambda th: -ic_filter(th, Xs, Yobs, y0, model, last, pi, TR, est)[3]
    best = None
    for s in ([TH0] if start is None else [start, TH0]):
        res = minimize(f, s, method='L-BFGS-B')
        if best is None or res.fun < best.fun: best = res
    return best.x, -best.fun


# ------------------------------------------------------------------ evaluation
def metrics(prob, target, rows):
    m = rows[None, :] & ~np.isnan(target); y = target[m]; s = prob[m]
    auc = roc_auc_score(y, s)
    k = max(1, int(round(0.1 * len(y)))); top = np.argsort(-s)[:k]
    cut = np.sort(s)[::-1][k - 1]; above = s > cut; tie = s == cut; slots = k - above.sum()
    lo = int(y[above].sum() + max(0, slots - (tie & (y == 0)).sum())); hi = int(y[above].sum() + min(slots, (tie & (y == 1)).sum()))
    return dict(auc=float(auc), top=int(y[top].sum()), top_lo=lo, top_hi=hi, n_on=int(y.sum()), n=int(len(y)), k=int(k))


def logit_scores(cols, target, TR):
    F = np.stack(cols, 2); C, T = target.shape
    m = TR[None, :] & ~np.isnan(target) & ~np.isnan(F).any(2)
    mdl = LogisticRegression(max_iter=2000).fit(F[m], target[m])
    Fa = np.where(np.isnan(F), 0.0, F)
    return mdl.predict_proba(Fa.reshape(-1, F.shape[2]))[:, 1].reshape(C, T), mdl


def pair_matrix(score, target, rows):
    """G[i, j] = 1 if onset row i outranks quiet row j, 1/2 for a tie; with the country index of each row."""
    m = rows[None, :] & ~np.isnan(target); cc, _ = np.where(m); y = target[m]; s = score[m]
    pos, neg = np.where(y == 1)[0], np.where(y == 0)[0]
    G = (s[pos][:, None] > s[neg][None, :]) + 0.5 * (s[pos][:, None] == s[neg][None, :])
    return G.astype(float), cc[pos], cc[neg]


def boot_mean_auc(pm_lists, C, nboot=10000, seed=20261218):
    """pm_lists: list over models of [pair_matrix per window]. Countries are resampled, the same draw for every
       model and window; scores are held fixed. Returns nboot x models array of the mean of the window AUCs."""
    rg = np.random.default_rng(seed); out = []; skipped = 0
    for _ in range(nboot):
        mult = np.bincount(rg.integers(0, C, C), minlength=C).astype(float); row = []; ok = True
        for L_ in pm_lists:
            a = []
            for G, cp, cn in L_:
                wp, wn = mult[cp], mult[cn]
                if wp.sum() == 0 or wn.sum() == 0: ok = False; break
                a.append((wp @ G @ wn) / (wp.sum() * wn.sum()))
            if not ok: break
            row.append(np.mean(a))
        if ok: out.append(row)
        else: skipped += 1
    return np.array(out), skipped


def delong_pair(sa, sb, target, rows):
    """DeLong, DeLong and Clarke-Pearson (1988) for two scores on the same rows of one window.
       Returns AUC_a, AUC_b, var_a, var_b, cov_ab (their S10/m + S01/n)."""
    m = rows[None, :] & ~np.isnan(target); y = target[m]
    out = []
    for s in (sa[m], sb[m]):
        pos, neg = s[y == 1], s[y == 0]
        psi = (pos[:, None] > neg[None, :]) + 0.5 * (pos[:, None] == neg[None, :])
        out.append((psi.mean(1), psi.mean(0), psi.mean()))
    (v10a, v01a, Aa), (v10b, v01b, Ab) = out
    mpos, nneg = len(v10a), len(v01a)
    S10 = np.cov(np.vstack([v10a, v10b])); S01 = np.cov(np.vstack([v01a, v01b]))
    Sg = S10 / mpos + S01 / nneg
    return Aa, Ab, Sg[0, 0], Sg[1, 1], Sg[0, 1], mpos, nneg


def hanley_mcneil_se(A, npos, nneg):
    """Hanley and McNeil (1982), equation (2) with the exponential approximation Q1 = A/(2-A), Q2 = 2A^2/(1+A)."""
    Q1 = A / (2 - A); Q2 = 2 * A ** 2 / (1 + A)
    return np.sqrt((A * (1 - A) + (npos - 1) * (Q1 - A ** 2) + (nneg - 1) * (Q2 - A ** 2)) / (npos * nneg))
