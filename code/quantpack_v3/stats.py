"""stats.py - statistical battery implementing gates G1-G11 of the repo (GATES_AND_RULES.md v2) plus extras.

Everything is a pure function of arrays/DataFrames produced by engine.py. Nothing here fabricates numbers: it only
transforms artifacts. Conventions: returns are fractions; bps = 1e-4; daily = UTC-day aggregation; 365 days/year (24/7 market).
"""
from __future__ import annotations
import math
from itertools import combinations
import numpy as np
import pandas as pd
from scipy import stats as sps

DAY = 86_400_000
GAMMA = 0.5772156649015329


# ----------------------------------------------------------------------------- bootstrap machinery
def stat_boot_idx(n, b, B, rng):
    """Politis-Romano stationary bootstrap indices, shape (B, n); mean block length b."""
    starts = rng.integers(0, n, size=(B, n))
    jump = rng.random((B, n)) < 1.0 / max(b, 1.0)
    jump[:, 0] = True
    pos = np.arange(n)[None, :]
    last = np.maximum.accumulate(np.where(jump, pos, 0), axis=1)
    base = np.take_along_axis(starts, last, axis=1)
    return (base + (pos - last)) % n


def default_block(n):
    return max(1.0, round(n ** (1.0 / 3.0)))


def boot_mean(x, B=2000, b=None, seed=7):
    x = np.asarray(x, float)
    n = len(x)
    if n < 5:
        return dict(mean=float(np.mean(x)) if n else np.nan, lb95=np.nan, ub95=np.nan, p_le0=np.nan)
    rng = np.random.default_rng(seed)
    idx = stat_boot_idx(n, b or default_block(n), B, rng)
    m = x[idx].mean(axis=1)
    return dict(mean=float(x.mean()), lb95=float(np.percentile(m, 5)), ub95=float(np.percentile(m, 95)), p_le0=float((m <= 0).mean()))


def boot_mean_cluster(df, B=2000, seed=7, cluster_days=7):
    """Cluster (calendar-week) stationary bootstrap of the per-trade mean: resamples whole entry weeks (blocks of weeks), so
    contemporaneous cross-asset trades and short-range dependence are kept together. Statistic = sum(ret)/count."""
    if len(df) < 10:
        return dict(mean=np.nan, lb95=np.nan, ub95=np.nan, p_le0=np.nan, n_clusters=0)
    wk = (df["entry_ts"].to_numpy() // (cluster_days * DAY)).astype(np.int64)
    g = pd.DataFrame({"w": wk, "r": df["ret"].to_numpy()}).groupby("w")["r"].agg(["sum", "count"]).sort_index()
    Sx, Nx = g["sum"].to_numpy(), g["count"].to_numpy().astype(float)
    k = len(Sx)
    if k < 8:
        return dict(mean=float(Sx.sum() / Nx.sum()), lb95=np.nan, ub95=np.nan, p_le0=np.nan, n_clusters=k)
    rng = np.random.default_rng(seed)
    idx = stat_boot_idx(k, default_block(k), B, rng)
    m = Sx[idx].sum(axis=1) / Nx[idx].sum(axis=1)
    return dict(mean=float(Sx.sum() / Nx.sum()), lb95=float(np.percentile(m, 5)), ub95=float(np.percentile(m, 95)),
                p_le0=float((m <= 0).mean()), n_clusters=k)


# ----------------------------------------------------------------------------- trade-level metrics
def profit_factor(x):
    x = np.asarray(x, float)
    g, l = x[x > 0].sum(), -x[x < 0].sum()
    return float(g / l) if l > 0 else (np.inf if g > 0 else np.nan)


def autocorr(x, k):
    x = np.asarray(x, float)
    x = x - x.mean()
    d = (x ** 2).sum()
    return float((x[k:] * x[:-k]).sum() / d) if d > 0 and len(x) > k else 0.0


def effective_n(x, K=10):
    x = np.asarray(x, float)
    n = len(x)
    if n < 8:
        return float(n)
    K = min(K, n // 4)
    s = sum((1 - k / (K + 1)) * autocorr(x, k) for k in range(1, K + 1))
    return float(max(1.0, min(n, n / max(1 + 2 * s, 0.1))))


def ljung_box(x, lags=10):
    x = np.asarray(x, float)
    n = len(x)
    if n < lags + 5:
        return dict(Q=np.nan, p=np.nan)
    Q = n * (n + 2) * sum(autocorr(x, k) ** 2 / (n - k) for k in range(1, lags + 1))
    return dict(Q=float(Q), p=float(sps.chi2.sf(Q, lags)))


def trade_metrics(r, label="net"):
    r = np.asarray(r, float)
    n = len(r)
    if n == 0:
        return dict(n=0)
    w, l = r[r > 0], r[r < 0]
    payoff = (w.mean() / -l.mean()) if len(w) and len(l) else np.nan
    tot = r.sum()
    srt = np.sort(r)[::-1]
    k5 = max(5, int(math.ceil(0.05 * n)))
    return dict(n=n, win_rate=float((r > 0).mean()), expectancy_bps=float(r.mean() * 1e4), median_bps=float(np.median(r) * 1e4),
                pf=profit_factor(r), payoff=float(payoff) if payoff == payoff else np.nan,
                skew=float(sps.skew(r)) if n > 2 else np.nan, kurt=float(sps.kurtosis(r, fisher=False)) if n > 3 else np.nan,
                sum_ret=float(tot), top5pct_share=float(srt[:k5].sum() / tot) if tot > 0 else np.nan,
                best5_share=float(srt[:5].sum() / tot) if tot > 0 else np.nan, effective_n=effective_n(r),
                ljung_box_p=ljung_box(r, 10)["p"])


# ----------------------------------------------------------------------------- equity-level metrics
def max_drawdown(eq):
    eq = np.asarray(eq, float)
    pk = np.maximum.accumulate(eq)
    dd = eq / pk - 1.0
    return float(dd.min()), dd


def equity_metrics(d, ann=365.0):
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    n = len(d)
    if n < 20:
        return dict(n_days=n)
    eq = np.cumprod(1 + d)
    mdd, dd = max_drawdown(np.concatenate([[1.0], eq]))
    mu, sd = d.mean(), d.std(ddof=1)
    dn = d[d < 0]
    dsd = math.sqrt((np.minimum(d, 0) ** 2).mean())
    cagr = eq[-1] ** (ann / n) - 1.0 if eq[-1] > 0 else -1.0
    q5, q1 = np.percentile(d, 5), np.percentile(d, 1)
    return dict(n_days=n, total_return=float(eq[-1] - 1), cagr=float(cagr), ann_vol=float(sd * math.sqrt(ann)),
                sharpe=float(mu / sd * math.sqrt(ann)) if sd > 0 else np.nan,
                sortino=float(mu / dsd * math.sqrt(ann)) if dsd > 0 else np.nan, max_dd=mdd,
                calmar=float(cagr / -mdd) if mdd < 0 else np.nan, ulcer=float(math.sqrt((dd ** 2).mean())),
                cvar95=float(d[d <= q5].mean()), cvar99=float(d[d <= q1].mean()),
                tail_ratio=float(abs(np.percentile(d, 95) / q5)) if q5 < 0 else np.nan,
                skew=float(sps.skew(d)), kurt=float(sps.kurtosis(d, fisher=False)),
                worst_day=float(d.min()), best_day=float(d.max()), ljung_box_p=ljung_box(d, 10)["p"],
                ljung_box_sq_p=ljung_box(d ** 2, 10)["p"])


def dd_bootstrap(d, B=1000, b=10, seed=11):
    d = np.asarray(d, float)
    n = len(d)
    if n < 30:
        return dict(p95=np.nan, median=np.nan)
    rng = np.random.default_rng(seed)
    idx = stat_boot_idx(n, b, B, rng)
    paths = np.cumprod(1 + d[idx], axis=1)
    pk = np.maximum.accumulate(np.concatenate([np.ones((B, 1)), paths], axis=1), axis=1)
    dd = (np.concatenate([np.ones((B, 1)), paths], axis=1) / pk - 1).min(axis=1)
    return dict(p95=float(-np.percentile(dd, 5)), median=float(-np.median(dd)))   # positive numbers


# ----------------------------------------------------------------------------- Sharpe inference (Bailey & Lopez de Prado)
def psr(sr, T, skew=0.0, kurt=3.0, sr0=0.0):
    den = 1 - skew * sr + (kurt - 1) / 4.0 * sr ** 2
    if T < 3 or den <= 0:
        return np.nan
    return float(sps.norm.cdf((sr - sr0) * math.sqrt(T - 1) / math.sqrt(den)))


def expected_max_sr(N, var_sr):
    N = max(int(N), 2)
    return math.sqrt(max(var_sr, 0.0)) * ((1 - GAMMA) * sps.norm.ppf(1 - 1.0 / N) + GAMMA * sps.norm.ppf(1 - 1.0 / (N * math.e)))


def dsr(sr, T, skew, kurt, n_trials, var_sr=None):
    var_sr = (1.0 / max(T, 2)) if var_sr is None else var_sr
    return psr(sr, T, skew, kurt, sr0=expected_max_sr(n_trials, var_sr))


def min_trl(sr, skew=0.0, kurt=3.0, sr_star=0.0, alpha=0.05):
    if sr <= sr_star:
        return np.inf
    z = sps.norm.ppf(1 - alpha)
    return float(1 + (1 - skew * sr + (kurt - 1) / 4.0 * sr ** 2) * (z / (sr - sr_star)) ** 2)


def n_required(ir, power=0.8, alpha=0.05):
    """Trades needed to detect a per-trade information ratio `ir` (one-sided t-test)."""
    return float(((sps.norm.ppf(1 - alpha) + sps.norm.ppf(power)) / ir) ** 2) if ir > 0 else np.inf


# ----------------------------------------------------------------------------- multiple testing: CSCV-PBO, White RC, Hansen SPA
def cscv_pbo(M, S=16, max_comb=3000, seed=3):
    """M: (T, N) return matrix of N candidate configurations. Returns PBO and logit distribution."""
    M = np.asarray(M, float)
    T, N = M.shape
    if N < 3 or T < S * 5:
        return dict(pbo=np.nan, n_combos=0)
    L = T // S
    blocks = [M[i * L:(i + 1) * L] for i in range(S)]
    combos = list(combinations(range(S), S // 2))
    rng = np.random.default_rng(seed)
    if len(combos) > max_comb:
        sel = rng.choice(len(combos), max_comb, replace=False)
        combos = [combos[i] for i in sel]
    def sr(a):
        s = a.std(axis=0, ddof=1)
        return np.where(s > 1e-12, a.mean(axis=0) / s, -np.inf)
    lam = []
    for c in combos:
        ins = np.concatenate([blocks[i] for i in c])
        oos = np.concatenate([blocks[i] for i in range(S) if i not in c])
        si, so = sr(ins), sr(oos)
        j = int(np.argmax(si))
        rank = (so <= so[j]).sum()           # 1..N
        w = rank / (N + 1.0)
        lam.append(math.log(w / (1 - w)))
    lam = np.array(lam)
    return dict(pbo=float((lam <= 0).mean()), n_combos=len(lam), logit_median=float(np.median(lam)))


def reality_check(D, B=1000, seed=5, spa=True):
    """D: (T, K) excess-return series of K candidates vs the null benchmark (0). Returns RC and SPA p-values."""
    D = np.asarray(D, float)
    T, K = D.shape
    if T < 50 or K < 1:
        return dict(rc_p=np.nan, spa_p=np.nan)
    rng = np.random.default_rng(seed)
    b = default_block(T)
    idx = stat_boot_idx(T, b, B, rng)
    mu = D.mean(axis=0)
    bm = np.stack([D[idx[i]].mean(axis=0) for i in range(B)])      # (B, K)
    V = math.sqrt(T) * mu.max()
    Vb = (math.sqrt(T) * (bm - mu)).max(axis=1)
    rc_p = float((Vb >= V).mean())
    om = np.maximum(math.sqrt(T) * bm.std(axis=0, ddof=1), 1e-12)
    Ts = max(0.0, (math.sqrt(T) * mu / om).max())
    thr = -om / math.sqrt(T) * math.sqrt(2 * math.log(math.log(max(T, 3))))
    mu_c = np.where(mu >= thr, mu, 0.0) if False else np.where(mu >= thr, mu, mu.clip(max=0))
    Tb = np.maximum(0.0, (math.sqrt(T) * (bm - mu_c) / om).max(axis=1))
    spa_p = float((Tb >= Ts).mean())
    return dict(rc_p=rc_p, spa_p=spa_p)


def timing_null(pos, ret, n=400, min_shift=None, seed=9):
    """Circular-shift placebo. pos (T,M) exposure held over bar t, ret (T,M) close-to-close asset returns.
    Statistic = sum(pos*ret) (gross). Shifting pos against ret destroys timing but keeps its autocorrelation/occupancy."""
    pos = np.nan_to_num(np.asarray(pos, float))
    ret = np.nan_to_num(np.asarray(ret, float))
    T = pos.shape[0]
    obs = float((pos * ret).sum())
    ms = min_shift or max(48, T // 20)
    rng = np.random.default_rng(seed)
    ks = rng.integers(ms, T - ms, size=n)
    null = np.array([float((np.roll(pos, int(k), axis=0) * ret).sum()) for k in ks])
    return dict(obs=obs, null_mean=float(null.mean()), null_sd=float(null.std(ddof=1)),
                z=float((obs - null.mean()) / max(null.std(ddof=1), 1e-12)), p=float((1 + (null >= obs).sum()) / (1 + n)))


def hac_alpha_beta(y, x, lags=5):
    y, x = np.asarray(y, float), np.asarray(x, float)
    m = ~(np.isnan(y) | np.isnan(x))
    y, x = y[m], x[m]
    n = len(y)
    if n < 30:
        return dict(alpha_daily=np.nan, beta=np.nan, t_alpha=np.nan, t_beta=np.nan)
    Xm = np.column_stack([np.ones(n), x])
    beta = np.linalg.lstsq(Xm, y, rcond=None)[0]
    e = y - Xm @ beta
    XtXi = np.linalg.inv(Xm.T @ Xm)
    S = (Xm * e[:, None]).T @ (Xm * e[:, None])
    for k in range(1, lags + 1):
        w = 1 - k / (lags + 1)
        G = (Xm[k:] * e[k:, None]).T @ (Xm[:-k] * e[:-k, None])
        S += w * (G + G.T)
    cov = XtXi @ S @ XtXi
    se = np.sqrt(np.diag(cov))
    se = np.where(se > 0, se, np.nan)
    return dict(alpha_daily=float(beta[0]), beta=float(beta[1]), t_alpha=float(beta[0] / se[0]), t_beta=float(beta[1] / se[1]),
                alpha_ann=float(beta[0] * 365))


# ----------------------------------------------------------------------------- calendar / split / concentration (G3, G4, G6)
def _month(ts):
    return pd.to_datetime(np.asarray(ts), unit="ms").strftime("%Y-%m").to_numpy()


def _week(ts):
    iso = pd.to_datetime(np.asarray(ts), unit="ms").isocalendar()
    return (iso["year"].astype(str) + "-" + iso["week"].astype(str).str.zfill(2)).to_numpy()


def purged_split(df, frac=0.7, min_oos=30):
    if len(df) < 20:
        return dict(ok=False, reason="n<20")
    t0, t1 = df["entry_ts"].min(), df["exit_ts"].max()
    cut = t0 + frac * (t1 - t0)
    ins, oos = df[df["exit_ts"] < cut], df[df["entry_ts"] >= cut]
    pi, po = profit_factor(ins["ret"]), profit_factor(oos["ret"])
    return dict(ok=bool(pi > 1 and po > 1 and len(oos) >= min_oos), pf_is=pi, pf_oos=po, n_is=len(ins), n_oos=len(oos),
                exp_oos_bps=float(oos["ret"].mean() * 1e4) if len(oos) else np.nan, dropped=len(df) - len(ins) - len(oos))


def purged_folds(df, k=5, min_n=10, need=0.7, min_scorable=3):
    if len(df) < 20:
        return dict(ok=False, reason="n<20")
    t0, t1 = df["entry_ts"].min(), df["exit_ts"].max()
    ed = np.linspace(t0, t1, k + 1)
    rows = []
    for i in range(k):
        f = df[(df["entry_ts"] >= ed[i]) & (df["exit_ts"] <= ed[i + 1])]
        rows.append(dict(fold=i, n=len(f), pf=profit_factor(f["ret"]) if len(f) else np.nan, exp_bps=float(f["ret"].mean() * 1e4) if len(f) else np.nan))
    sc = [r for r in rows if r["n"] >= min_n]
    good = [r for r in sc if r["pf"] > 1]
    ok = len(sc) >= min_scorable and len(good) / max(len(sc), 1) >= need
    return dict(ok=bool(ok), folds=rows, scorable=len(sc), green=len(good))


def month_buckets(df, min_trades=5, min_buckets=6, need_green=0.6, worst=-0.15):
    if len(df) == 0:
        return dict(ok=False)
    m = _month(df["exit_ts"])
    g = df.assign(m=m).groupby("m").agg(n=("ret", "size"), pnl=("pnl_eq", "sum"))
    sc = g[g["n"] >= min_trades]
    if len(sc) < min_buckets:
        return dict(ok=False, scored=len(sc), reason="fewer than 6 scored buckets")
    green = float((sc["pnl"] > 0).mean())
    wst = float(sc["pnl"].min())
    return dict(ok=bool(green >= need_green and wst >= worst), scored=len(sc), green=green, worst=wst)


def concentration(df):
    r = df["ret"].to_numpy()
    n = len(r)
    if n < 20:
        return dict(ok=False)
    k = max(5, int(math.ceil(0.05 * n)))
    top = float(np.sort(r)[:-k].sum())
    mo, wk = _month(df["exit_ts"]), _week(df["exit_ts"])
    sm, sw = pd.Series(r).groupby(mo).sum(), pd.Series(r).groupby(wk).sum()
    best_m_removed = float(r.sum() - sm.max())
    best_w_removed = float(r.sum() - sw.max())
    return dict(ok=bool(top > 0 and best_m_removed > 0 and best_w_removed > 0), after_top5pct=top, after_best_month=best_m_removed,
                after_best_week=best_w_removed, total=float(r.sum()))


# ----------------------------------------------------------------------------- costs (G8)
def cost_stress(df, rt_base, rts=(11, 14, 22), gate_cost=None):
    mid = df["mid_ret"].to_numpy()
    fund = df["fund"].to_numpy()
    cost = df["cost"].to_numpy()
    out = {}
    for rt in list(rts) + [2 * (gate_cost or rt_base)]:
        r = mid - fund - cost * (rt / rt_base)
        out[f"rt{rt:g}"] = dict(exp_bps=float(r.mean() * 1e4), pf=profit_factor(r))
    num, den = (mid - fund).mean(), cost.mean()
    be = rt_base * num / den if den > 0 else np.nan
    out["breakeven_rt_bps"] = float(be)
    out["breakeven_side_bps"] = float(be / 2)
    out["edge_cost_ratio"] = float(be / rt_base) if be == be else np.nan
    gc = gate_cost or rt_base
    out["ok"] = bool(out[f"rt{2 * gc:g}"]["pf"] > 1 and be >= 2 * gc)
    return out


def win_rate_margin(r):
    r = np.asarray(r, float)
    if len(r) == 0:
        return dict(ok=False)
    w, l = r[r > 0], r[r < 0]
    wr = float((r > 0).mean())
    if len(l) == 0:
        return dict(ok=True, win_rate=wr, margin_pp=np.nan)
    payoff = w.mean() / -l.mean() if len(w) else 0.0
    be = 1.0 / (1.0 + payoff)
    return dict(ok=bool(wr < 0.75 or wr - be >= 0.05), win_rate=wr, breakeven_wr=float(be), margin_pp=float((wr - be) * 100))


# ----------------------------------------------------------------------------- the gate sheet
def gate_sheet(df, daily, bench_daily, pos=None, ret_cc=None, rt_base=11.0, sizing=None, n_trials=1, grid_M=None,
               grid_D=None, min_per_symbol=30, pre_registered=False, holdout_locked=False, syms=None, seed=1):
    """df: trades DataFrame (engine.portfolio). daily: strategy daily returns. bench_daily: BTC daily returns aligned by day id
    (dict day->ret) or array same length. Returns dict(gates=..., metrics=...)."""
    G, M = {}, {}
    if len(df):
        df = df.sort_values("entry_ts").reset_index(drop=True)
    r = df["ret"].to_numpy() if len(df) else np.array([])
    tm = trade_metrics(r)
    M["trade"] = tm
    M["equity"] = equity_metrics(daily) if daily is not None else {}
    # G1
    bm = boot_mean_cluster(df, seed=seed) if len(r) >= 10 else dict(lb95=np.nan, mean=np.nan, n_clusters=0)
    G["G1"] = dict(ok=bool(bm["lb95"] > 0 and tm.get("pf", 0) > 1.2), lb95_bps=float(bm["lb95"] * 1e4) if bm["lb95"] == bm["lb95"] else np.nan,
                   mean_bps=float(bm["mean"] * 1e4) if bm["mean"] == bm["mean"] else np.nan, pf=tm.get("pf"), n_clusters=bm.get("n_clusters"),
                   method="calendar-week cluster stationary bootstrap")
    # G2
    nbs = df.groupby("sym").size().to_dict() if len(df) else {}
    syms = syms or list(nbs)
    per_ok = all(nbs.get(s, 0) >= min_per_symbol for s in syms) if len(syms) > 1 else True
    G["G2"] = dict(ok=bool(len(df) >= 100 and per_ok), n=len(df), effective_n=tm.get("effective_n"), n_by_symbol=nbs,
                   min_per_symbol=min_per_symbol, per_symbol_ok=per_ok)
    # G3, G4, G6
    G["G3a"] = purged_split(df) if len(df) else dict(ok=False)
    G["G3b"] = purged_folds(df) if len(df) else dict(ok=False)
    G["G3"] = dict(ok=bool(G["G3a"]["ok"] and G["G3b"]["ok"]))
    G["G4"] = month_buckets(df) if len(df) else dict(ok=False)
    G["G6"] = concentration(df) if len(df) else dict(ok=False)
    # G5
    if daily is not None and bench_daily is not None and len(daily) == len(bench_daily):
        hb = hac_alpha_beta(daily, bench_daily)
        sd_s, sd_b = np.nanstd(daily), np.nanstd(bench_daily)
        bh = np.cumprod(1 + np.asarray(bench_daily) * (sd_s / sd_b if sd_b > 0 else 0))[-1] - 1
        tot = float(np.prod(1 + daily) - 1)
        net = float(np.nanmean(np.nansum(pos, axis=1))) if pos is not None else np.nan
        gross = float(np.nanmean(np.nansum(np.abs(pos), axis=1))) if pos is not None else np.nan
        directional = bool(gross > 0 and abs(net) / gross > 0.25)
        G["G5"] = dict(ok=bool((tot > bh) if directional else hb["t_alpha"] > 2), directional=directional,
                       t_alpha=hb["t_alpha"], beta=hb["beta"], alpha_ann=hb.get("alpha_ann"), total_return=tot, volmatched_bh=float(bh))
    else:
        G["G5"] = dict(ok=False, reason="no benchmark")
    # G7
    eqm = M["equity"]
    if eqm.get("sharpe") == eqm.get("sharpe") and eqm.get("n_days", 0) > 30:
        sr_d = eqm["sharpe"] / math.sqrt(365.0)
        varsr = float(np.var([c.mean() / c.std(ddof=1) for c in grid_M.T if c.std() > 0], ddof=1)) if grid_M is not None and grid_M.shape[1] > 2 else None
        d = dsr(sr_d, eqm["n_days"], eqm["skew"], eqm["kurt"], n_trials, varsr)
        G["G7"] = dict(ok=bool(d > 0.95), dsr=d, psr0=psr(sr_d, eqm["n_days"], eqm["skew"], eqm["kurt"]), n_trials=n_trials,
                       min_trl_days=min_trl(sr_d, eqm["skew"], eqm["kurt"]))
        if grid_M is not None and grid_M.shape[1] >= 3:
            pb = cscv_pbo(grid_M)
            G["G7"]["pbo"] = pb["pbo"]
        if grid_D is not None:
            G["G7"].update(reality_check(grid_D))
        # the repo's G7 is "DSR or PBO or RC/SPA": the pack gates on DSR (ok) and reports the alternative route separately
        pbo_, spa_ = G["G7"].get("pbo", np.nan), G["G7"].get("spa_p", np.nan)
        G["G7"]["alt_route_ok"] = bool(pbo_ == pbo_ and pbo_ < 0.5 and spa_ == spa_ and spa_ < 0.05)
    else:
        G["G7"] = dict(ok=False, reason="insufficient daily history")
    # G8
    G["G8"] = cost_stress(df, rt_base) if len(df) else dict(ok=False)
    # G9
    sz = sizing or {}
    lev_declared = sz.get("lev_cap") is not None
    ddb = dd_bootstrap(daily) if daily is not None else dict(p95=np.nan)
    liq = False
    if len(df) and "mae" in df:
        mm = sz.get("maint_margin", 0.005)
        w = df["w"].to_numpy()
        liq = bool(((df["mae"].to_numpy() >= (1.0 / np.maximum(w, 1e-9) - mm)) & (w > 0)).any())
    G["G9"] = dict(ok=bool(lev_declared and ddb["p95"] == ddb["p95"] and ddb["p95"] <= 0.35 and not liq and "mae" in df),
                   p95_max_dd=ddb["p95"], median_max_dd=ddb.get("median"), liquidation_touch=liq, leverage_declared=lev_declared)
    G["G10"] = dict(ok=bool(pre_registered and holdout_locked), pre_registered=pre_registered, holdout_locked=holdout_locked)
    G["G11"] = win_rate_margin(r)
    # extras
    if pos is not None and ret_cc is not None:
        M["timing_null"] = timing_null(pos, ret_cc)
    M["verdict"] = dict(passed=[k for k, v in G.items() if isinstance(v, dict) and v.get("ok") is True and k not in ("G3a", "G3b")],
                        failed=[k for k, v in G.items() if isinstance(v, dict) and v.get("ok") is False and k not in ("G3a", "G3b")])
    M["verdict"]["all_pass"] = bool(not M["verdict"]["failed"])
    return dict(gates=G, metrics=M)
