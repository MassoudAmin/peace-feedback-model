"""realtime_monthly_lib.py
Monthly death inputs as released. Imported by the monthly realtime scripts.

The shipped monthly scripts build every death input as a sum over the last k months of a
country-month series taken from release 26.1. Here the same sum is taken over what was on record in
the predictor month m: an event counts only if its unit (state-based pair, non-state pair, actor of
one-sided violence) had entered the record by m (code/build_realtime_monthly_inputs.py).

    known(x, k)[c, m] = sum over the months m-k+1 .. m of the deaths in c on record in month m

Rules
  recorded   release 26.1 (the shipped scripts; the control)
  month      a unit enters in the month its deaths within a calendar year reach 25 (primary)
  year       a unit enters in January of its first 25-death year (lenient: the annual rule carried
             to months; it lets the months before the crossing see the crossing)

Reads panels/monthly_panel_ucdp.csv and panels/pre_entry_events.csv.
"""
import numpy as np, pandas as pd
KIND = {'sb': 1, 'ns': 2, 'os': 3}

def panel():
    d = pd.read_csv('panels/monthly_panel_ucdp.csv'); countries = sorted(d.country.unique()); months = sorted(d.ym.unique())
    return d, countries, months

def roll(x, k):
    """Sum over months t-k+1..t (shorter at the start), as code/within_country.py."""
    c = np.cumsum(x, 1); out = c.copy(); out[:, k:] = c[:, k:] - c[:, :-k]; return out

def pre_events(rule='month'):
    """Events dated before their unit entered the record, with the month index of entry under the rule."""
    q = pd.read_csv('panels/pre_entry_events.csv', keep_default_na=False)
    q['entry_rule'] = q.entry if rule == 'month' else q.first_year.astype(str) + '-01'
    return q[q.ym < q.entry_rule].copy()

def hidden(unit_idx, m_idx, e_idx, best, n_units, T, k):
    """Deaths that fall in the last k months and were not on record: array [unit, month].
    A row dated month m' whose unit enters in month e is missing from the record in months m' .. e-1."""
    h = np.zeros((n_units, T))
    for u, m, e, b in zip(unit_idx, m_idx, e_idx, best):
        t1 = min(e - 1, m + k - 1, T - 1)
        if t1 >= m: h[u, m:t1 + 1] += b
    return h

class Known:
    """As-released rolling sums for country-month series."""
    def __init__(self, rule='month'):
        self.rule = rule; d, self.countries, self.months = panel(); self.T = len(self.months)
        self.ci = {c: i for i, c in enumerate(self.countries)}; self.mi = {m: i for i, m in enumerate(self.months)}
        self.x = {k: d.pivot(index='country', columns='ym', values=k).reindex(index=self.countries, columns=self.months).values.astype(float) for k in KIND}
        if rule != 'recorded':
            q = pre_events(rule); q = q[q.country.isin(self.ci) & q.ym.isin(self.mi)]
            q['e'] = q.entry_rule.map(self.mi).fillna(self.T).astype(int); self.q = q                      # entry after the panel ends: never on record
    def series(self, kinds):
        return sum(self.x[k] for k in kinds)
    def known(self, kinds, k):
        """Deaths of the given kinds over the last k months as on record in each month."""
        full = roll(self.series(kinds), k)
        if self.rule == 'recorded': return full
        q = self.q[self.q.kind.isin([KIND[z] for z in kinds])]
        return full - hidden(q.country.map(self.ci).values.astype(int), q.ym.map(self.mi).values.astype(int), q.e.values, q.best.values, len(self.countries), self.T, k)
    def record_at(self, kinds, t):
        """The whole monthly series of the given kinds as on record in month t: array [country, month], months 0..t."""
        out = self.series(kinds)[:, :t + 1].copy()
        if self.rule != 'recorded':
            q = self.q[self.q.kind.isin([KIND[z] for z in kinds])]; q = q[(q.ym.map(self.mi) <= t) & (q.e > t)]
            np.subtract.at(out, (q.country.map(self.ci).values.astype(int), q.ym.map(self.mi).values.astype(int)), q.best.values)   # astype: an empty selection maps to an object array in pandas 3.1
        return out
