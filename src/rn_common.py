"""Estimators shared by both studies: cross-fitted doubly robust effect of a yes/no exposure, clustered by lifter."""
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


def models(kind, seed):
    if kind == "standard":
        from sklearn.linear_model import LogisticRegression, Ridge
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import SplineTransformer, StandardScaler
        pre = lambda: (StandardScaler(), SplineTransformer(n_knots=4, degree=3, extrapolation="linear"), StandardScaler())
        return make_pipeline(*pre(), LogisticRegression(C=0.1, max_iter=2000)), make_pipeline(*pre(), Ridge(100.0))
    if kind == "boosting":
        from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
        kw = dict(max_iter=120, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=40, random_state=seed)
        return HistGradientBoostingClassifier(**kw), HistGradientBoostingRegressor(**kw)
    from tabicl import TabICLClassifier, TabICLRegressor
    return TabICLClassifier(random_state=seed), TabICLRegressor(random_state=seed)


def effect(X, t, y, ids, kind, seed=0, full=False):
    """Average effect of t on y: (estimate, low, high). kind 'unadjusted' is the plain difference."""
    t, y = t.astype(float), y.astype(float)
    if kind == "unadjusted":
        phi, e = t * (y - y[t == 1].mean()) / t.mean() - (1 - t) * (y - y[t == 0].mean()) / (1 - t.mean()), y[t == 1].mean() - y[t == 0].mean()
    else:
        u = np.unique(ids)
        f = np.random.default_rng(seed).integers(0, 2, len(u))[np.searchsorted(u, ids)]
        p, m0, m1 = np.empty(len(y)), np.empty(len(y)), np.empty(len(y))
        binary = set(np.unique(y)) <= {0.0, 1.0}
        for k in (0, 1):
            tr, te = f != k, f == k
            p[te] = models(kind, seed)[0].fit(X[tr], t[tr]).predict_proba(X[te])[:, 1]
            for v, m in ((0, m0), (1, m1)):
                c, r = models(kind, seed); q = tr & (t == v)
                m[te] = c.fit(X[q], y[q]).predict_proba(X[te])[:, 1] if binary else r.fit(X[q], y[q]).predict(X[te])
        p = np.clip(p, 0.02, 0.98)
        phi = m1 - m0 + t * (y - m1) / p - (1 - t) * (y - m0) / (1 - p)
        e = phi.mean(); phi = phi - e
    if full:
        return e, phi
    se = np.sqrt((pd.Series(phi).groupby(ids).sum() ** 2).sum()) / len(y)
    return e, e - 1.96 * se, e + 1.96 * se


def meets(parquet, salt, exploration=True):
    """Raw full meets 2012 to 2019 with nine attempts on record; one meet per lifter, by a fixed hash; 30% of lifters."""
    import duckdb, hashlib
    h = lambda s: int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    c = duckdb.connect()
    cols = ", ".join(f"{l}{i}Kg as {l[0].lower()}{i}" for l in ("Squat", "Bench", "Deadlift") for i in (1, 2, 3))
    d = c.sql(f"""select Name, Sex, Date, Age age, BodyweightKg bw, TotalKg total, MeetCountry='USA' usa, coalesce(Tested,false) tested, {cols}
        from '{parquet}' where Event='SBD' and Equipment='Raw' and BodyweightKg>0 and Sex in ('M','F') and Date>='2005-01-01' and Date<'2020-01-01'
          and Squat1Kg is not null and Bench1Kg is not null and Deadlift1Kg is not null
        qualify row_number() over (partition by Name, Date order by TotalKg desc nulls last)=1 order by Name, Date""").df()
    keep = {n: (h(f"{salt}|{n}") < 0.30) == exploration for n in d.Name.unique()}
    d = d[d.Name.map(keep)].reset_index(drop=True)
    for l in "sbd":                                         # best made so far, before this meet
        best = d[[f"{l}{i}" for i in (1, 2, 3)]].clip(lower=0).max(axis=1)
        d[f"{l}_best"] = best.groupby(d.Name).transform(lambda v: v.shift().cummax())
    d["n_prior"] = d.groupby("Name").cumcount()
    d = d[d.Date >= "2012-01-01"].copy()
    d["pick"] = [h(f"{n}|{x}") for n, x in zip(d.Name, d.Date)]
    d = d.sort_values("pick").drop_duplicates("Name").sort_values(["Name"]).reset_index(drop=True)
    d["id"], d["male"], d["year"], d["usa"], d["tested"] = np.arange(len(d)), (d.Sex == "M").astype(int), d.Date.dt.year, d.usa.astype(int), d.tested.astype(int)
    d["age"] = d.age.fillna(-1)
    return d.drop(columns=["Name", "pick"])


OFFSETS = {"kg": 50.0}
LB = np.array([92.5, 137.5, 182.5, 227.5, 272.5, 317.5])     # first 2.5 kg step at or above 200, 300, ... 700 lb


def thirds(d, seed=0):
    """Third attempts after a made second attempt, weights in 2.5 kg steps."""
    out = []
    for l in "sbd":
        a1, a2, a3 = d[f"{l}1"], d[f"{l}2"], d[f"{l}3"]
        k = (a2 > 0) & a3.notna() & (a3 != 0) & (a2 % 2.5 == 0) & (a3.abs() % 2.5 == 0) & (a3.abs() >= a2)
        q = d[k]
        out.append(pd.DataFrame(dict(id=q.id, lift="sbd".index(l), male=q.male, age=q.age, bw=q.bw, year=q.year, usa=q.usa, tested=q.tested,
            n_prior=q.n_prior, a2=a2[k], a3=a3[k].abs(), made=(a3[k] > 0).astype(int), jump12=100 * (a2[k] / a1[k].abs() - 1),
            opener_made=(a1[k] > 0).astype(int), vs_best=(a2[k] / q[f"{l}_best"].where(q[f"{l}_best"] > 0)).fillna(-1), rel=a2[k] / q.bw)))
    t = pd.concat(out, ignore_index=True)
    t["level"] = t.a2 + np.random.default_rng(seed).uniform(-25, 25, len(t))    # rough level only: the exact weight gives the exposure away
    t["rel"] = t.level / t.bw                                                    # relative load from the rough level, or it would reveal the weight
    t["vs_best"], t["jump12"] = t.vs_best.where(t.vs_best < 0, t.vs_best.clip(0.7, 1.3)).round(2), t.jump12.clip(0, 40).round(0)
    t["jump"] = t.a3 - t.a2
    t["gain"] = t.jump * t.made
    ten = np.ceil((t.a2 + 1) / 10) * 10                                         # next multiple of ten above the second attempt
    t["next_ten"] = (t.a3 == ten).astype(int)
    r = t.a2 % 50
    near = r.isin([40, 42.5, 45]) & (t.a2 > 50)
    ctrl = r.isin([10, 12.5, 15, 20, 22.5, 25, 30, 32.5, 35]) & (t.a2 > 50)
    t["kg"] = np.where(near, 1.0, np.where(ctrl, 0.0, np.nan))                  # 5 to 10 kg below a multiple of 50, or of another ten
    gap = np.min(np.where(LB[None] - t.a2.to_numpy()[:, None] > 0, LB[None] - t.a2.to_numpy()[:, None], 1e9), axis=1)
    t["on_lb"] = np.isin(t.a3, LB).astype(int)
    t["lb"] = np.where(np.isin(gap, [5, 7.5, 10]), 1.0, np.where(np.isin(gap, [15, 17.5, 20, 25, 27.5, 30, 35, 37.5, 40]), 0.0, np.nan))
    t["same_step_lb"] = (t.jump == np.where(np.isin(gap % 10, [5]), 5, np.where(np.isin(gap % 10, [7.5]), 7.5, 10))).astype(int)
    return t


X = ["lift", "male", "age", "bw", "year", "usa", "tested", "n_prior", "jump12", "opener_made", "vs_best", "rel", "level"]
