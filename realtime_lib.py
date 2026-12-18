"""realtime_lib.py
Death inputs "as released" for the yearly panel. Imported by the realtime_* scripts.

A yearly predictor row is a country c in year t. Its death inputs are log(1 + deaths) of year t,
t-1, t-2, ... The shipped panel takes all of them from UCDP release 26.1. This module returns the
same inputs as a forecaster would have had them in year t:

    cube(version)[c, t, s] = log(1 + state-based deaths in country c in year 1990 + s,
                                 as known when year 1991 + t was the latest year on record)

for s = 0 .. t + 1 (years 1990 .. 1991 + t); later entries are NaN and are never read.

Versions
  recorded   release 26.1 for every row (the shipped panel; the control)
  dyadic     the annual-release rule, with each pair's first 25-death year taken from the UCDP
             Dyadic Dataset 26.1, which runs from 1946 (primary version)
  strict     the rule with the first 25-death year taken from the shipped pair panel, which starts
             in 1989: a pair that reached 25 deaths before 1989 counts as unknown until its first
             25-death year in the panel (removes counts a forecaster had)
  lenient    as strict, except that every pair with recorded deaths in 1989 or 1990 counts as
             established from the start (keeps some counts a forecaster did not have)
  vintage    the releases as published: for predictor years 2015-2024 the global GED release whose
             last data year is the predictor year (5.0, 17.1, ..., 25.1); the dyadic rule before 2015,
             when no global event release existed. Syria, absent from the global releases before
             20.1, is taken from the dyadic rule for 2015-2018.
  snapshot   (needs tr_end) as vintage for rows after tr_end; rows up to tr_end all take the one
             release whose last data year is tr_end (2015: release 5.0; 2020: release 21.1), which is
             what a forecaster who kept only the latest release would have fitted on.

Reads panels/panel2.csv, panels/pair_country_year.csv, panels/deaths_by_release.csv.
"""
import numpy as np, pandas as pd
YEARS = np.arange(1991, 2025)                     # predictor years (panel rows)
DATA_YEARS = np.arange(1990, 2025)                # years held in the cube
REL = {2015: 'r5_0', 2016: 'r17_1', 2017: 'r18_1', 2018: 'r19_1', 2019: 'r20_1', 2020: 'r21_1', 2021: 'r22_1', 2022: 'r23_1', 2023: 'r24_1', 2024: 'r25_1'}
NO_SYRIA = {2015, 2016, 2017, 2018}               # releases 5.0 to 19.1 hold no events in Syria

def countries():
    return sorted(pd.read_csv('panels/panel2.csv', usecols=['country']).country.unique())

def _grid(df, col, cs):
    ci = {c: i for i, c in enumerate(cs)}
    g = np.zeros((len(cs), len(DATA_YEARS)))
    d = df[df.year.isin(DATA_YEARS) & df.country.isin(cs)]
    np.add.at(g, (d.country.map(ci).values, (d.year - DATA_YEARS[0]).values), d[col].values.astype(float))
    return g

def deaths(version='recorded', tr_end=None):
    """Deaths, not logs: array [country, predictor year, data year]."""
    cs = countries(); C, T, S = len(cs), len(YEARS), len(DATA_YEARS)
    rel = pd.read_csv('panels/deaths_by_release.csv')
    rec = _grid(rel, 'r26_1', cs)                                            # release 26.1
    D = np.repeat(rec[:, None, :], T, axis=1)
    if version == 'recorded':
        pass
    elif version in ('dyadic', 'strict', 'lenient', 'vintage', 'snapshot'):
        key = 'first25_' + (version if version in ('strict', 'lenient') else 'dyadic')
        pc = pd.read_csv('panels/pair_country_year.csv')
        pre = pc[(pc.year < pc[key]) & pc.year.isin(DATA_YEARS)]              # deaths before the pair's first 25-death year
        ci = {c: i for i, c in enumerate(cs)}
        for c, y, b, f in zip(pre.country.map(ci).values, pre.year.values, pre.best.values, pre[key].values):
            # invisible in every predictor year t with y <= t < first25
            t0, t1 = max(y, YEARS[0]) - YEARS[0], min(f - 1, YEARS[-1]) - YEARS[0]
            if t1 >= t0: D[c, t0:t1 + 1, y - DATA_YEARS[0]] -= b
        assert D.min() >= 0
        if version in ('vintage', 'snapshot'):
            syria = cs.index('Syria')
            for t, yr in enumerate(YEARS):
                src = yr if version == 'vintage' or yr > tr_end else tr_end
                if src not in REL: continue                                  # before 2015: the rule
                r = _grid(rel[rel[REL[src]] >= 0], REL[src], cs)
                if src in NO_SYRIA: r[syria] = D[syria, src - YEARS[0]]
                D[:, t, :] = r
    else:
        raise ValueError(version)
    for t in range(T): D[:, t, t + 2:] = np.nan                               # nothing after the predictor year
    return D

def cube(version='recorded', tr_end=None):
    """log(1 + deaths). Where a count equals the release-26.1 count, the logarithm stored in panel2.csv is used, so that
    version 'recorded' returns the shipped inputs to the last bit and the other versions differ only where the counts differ."""
    D = deaths(version, tr_end); D26 = deaths('recorded')
    p = pd.read_csv('panels/panel2.csv', usecols=['country', 'year', 'ldeaths', 'ldeaths_prev']); cs = countries(); ci = {c: i for i, c in enumerate(cs)}
    L = np.full((len(cs), len(DATA_YEARS)), np.nan)
    L[p.country.map(ci).values, (p.year - DATA_YEARS[0]).values] = p.ldeaths.values
    q = p[p.year == YEARS[0]]; L[q.country.map(ci).values, 0] = q.ldeaths_prev.values
    assert np.allclose(L, np.log1p(D26[:, -1, :]), atol=1e-12)
    with np.errstate(invalid='ignore'):
        return np.where(D == D26, np.repeat(L[:, None, :], len(YEARS), axis=1) + 0 * D, np.log1p(D))

def panel_columns(version='recorded', tr_end=None):
    """The two death columns of panel2.csv, rebuilt: ldeaths (year t) and ldeaths_prev (year t-1) as known in year t."""
    V = cube(version, tr_end); cs = countries(); T = len(YEARS); tt = np.arange(T)
    out = pd.DataFrame({'country': np.repeat(cs, T), 'year': np.tile(YEARS, len(cs)),
                        'ldeaths': V[:, tt, tt + 1].reshape(-1), 'ldeaths_prev': V[:, tt, tt].reshape(-1)})
    return out

def panel(version='recorded', tr_end=None):
    """panel2.csv with the two death columns replaced; every other column, the outcomes and the at-risk sample are as shipped."""
    p = pd.read_csv('panels/panel2.csv')
    if version == 'recorded': return p
    q = panel_columns(version, tr_end)
    return p.drop(columns=['ldeaths', 'ldeaths_prev']).merge(q, on=['country', 'year'], how='left')[p.columns.tolist()]

def auc(y, s):
    from sklearn.metrics import roc_auc_score
    return roc_auc_score(y, s)
