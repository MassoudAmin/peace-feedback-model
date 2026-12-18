"""
candidate_events_check.py - what a real-time record of small violence would buy: the UCDP Candidate Events Dataset.

Usage:  python3 book_checks/code/candidate_events_check.py [<pkg_root> <data_dir> <candidate_dir> <realtime_npz> <out_dir> [nboot]]
        (defaults: the repository root, data/, data/, book_checks/data/realtime_record.npz, book_checks/outputs/)

UCDP Candidate (Hegre et al. 2020; codebook 1.5, Hogbladh 2026) is released monthly and keeps every event that meets
the definition of an event "regardless of the annual threshold"; GED keeps a pair's events only once the pair has
reached 25 deaths in some year.  The year-end Candidate files (January to December, released in January of the next
year) are on the UCDP older-versions page for 2020-2024 with global coverage; the 2018 and 2019 files cover Africa
only and are not used in the forecast test.

A.  For the pair-country-years 2020-2024 whose deaths the annual-release rule hides (pair not yet included at the
    end of that year, deaths in the complete record 26.1), how many deaths did the year-end Candidate file show for
    the same pair, country and year?
B.  Forecast test on the last window (rows 2021-2024, 11 onsets; fit through 2020): history + small violence with
    (i) the rule-based real-time record, (ii) that record plus the Candidate deaths of pairs not yet included,
    (iii) release 26.1.  Models are fitted on the rule-based record; only the test inputs change in (ii).
"""
import sys, os, json, glob, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import observer_lib as o
from bc_paths import ROOT, DATA, RECORD, OUT
warnings.filterwarnings('ignore')
root, raw, cdir, npz, outdir = sys.argv[1:6] if len(sys.argv) > 5 else (ROOT, DATA, DATA, RECORD, OUT); NBOOT = int(sys.argv[6]) if len(sys.argv) > 6 else 10000
d = o.load(root, npz); C, T = d.C, d.T; years = o.YEARS; ON = d.ON; ci = d.ci
Z = np.load(npz); f25 = Z['f25']; pairs = Z['pairs']; pidx = {int(p_): i for i, p_ in enumerate(pairs)}

# ---- complete record by pair, country, year (GED 26.1), 2018-2024
g = pd.read_csv(f'{raw}/GEDEvent_v26_1.csv', usecols=['year', 'type_of_violence', 'dyad_new_id', 'dyad_name', 'country', 'best'], low_memory=False)
sb = g[(g.type_of_violence == 1) & (g.year >= 2018) & (g.year <= 2024)]
Lp = sb.groupby(['dyad_new_id', 'country', 'year']).best.sum()
dname = sb.groupby('dyad_new_id').dyad_name.first().to_dict()

# ---- Candidate, year-end files 2020-2024 (state-based events dated in the file's year)
cand = []
for y in range(2020, 2025):
    f = f'{cdir}/GEDEvent_v{y - 2000}_01_{y - 2000}_12.csv'
    x = pd.read_csv(f, usecols=['id', 'year', 'type_of_violence', 'dyad_new_id', 'dyad_name', 'country', 'best', 'code_status', 'active_year'], low_memory=False)
    n_all = len(x); x = x[(x.type_of_violence == 1) & (x.year == y)]
    print(f'Candidate {os.path.basename(f)}: {n_all} events, {len(x)} state-based dated {y}, {int(x.best.sum())} deaths; code_status Clear in {100 * (x.code_status == "Clear").mean():.0f}% of them; countries not in the panel: {sorted(set(x.country) - set(d.countries))}')
    cand.append(x)
cand = pd.concat(cand); cand = cand[cand.country.isin(d.countries)]
Cp = cand.groupby(['dyad_new_id', 'country', 'year']).best.sum()
Cp_clear = cand[cand.code_status == 'Clear'].groupby(['dyad_new_id', 'country', 'year']).best.sum()

# ---- A. the hidden pair-country-years
rows = []
for (pid, c, y), n in Lp.items():
    if y < 2020 or n <= 0: continue
    if f25[pidx[int(pid)]] > y:                                     # not yet included at the end of year y
        rows.append((int(pid), dname[pid], c, int(y), int(n), int(Cp.get((pid, c, y), 0)), int(Cp_clear.get((pid, c, y), 0)), int(f25[pidx[int(pid)]])))
H = pd.DataFrame(rows, columns=['pair', 'name', 'country', 'year', 'complete', 'candidate', 'candidate_clear', 'first25'])
print(f'\n== A. pair-country-years 2020-2024 hidden by the annual-release rule: {len(H)}, deaths in the complete record {H.complete.sum()}')
print(f'   the year-end Candidate file shows deaths for the same pair, country and year in {(H.candidate > 0).sum()} of {len(H)}; deaths shown {H.candidate.sum()} (code_status Clear: {H.candidate_clear.sum()})')
print(f'   share of the hidden deaths carried in real time: sum of min(candidate, complete) / complete = {np.minimum(H.candidate, H.complete).sum()} / {H.complete.sum()} = {np.minimum(H.candidate, H.complete).sum() / H.complete.sum():.3f}')
for yv, gdf in H.groupby('year'):
    print(f'      {yv}: {len(gdf)} hidden pair-country-years, {gdf.complete.sum()} deaths; Candidate shows some in {(gdf.candidate > 0).sum()}, {np.minimum(gdf.candidate, gdf.complete).sum()} deaths')
print(H.sort_values(['year', 'country']).to_string(index=False, max_colwidth=52))

# ---- candidate deaths of pairs not yet included at vintage t (including pairs that never enter GED), by country-year
def extra(y, t):
    """Candidate state-based deaths in each country in year y from pairs not included at the end of year t."""
    v = np.zeros(C)
    for (pid, c, yy), n in Cp.items():
        if yy != y: continue
        inc = (int(pid) in pidx) and (f25[pidx[int(pid)]] <= t)
        if not inc: v[ci[c]] += n
    return v
EX = {(y, t): extra(y, t) for t in range(2020, 2025) for y in (t - 1, t) if y >= 2020}
never = cand[~cand.dyad_new_id.isin(list(pidx))]
print(f'\nCandidate state-based deaths 2020-2024 in pairs that are not in GED 26.1 at all: {int(never.best.sum())} deaths in {never.groupby(["country", "year"]).ngroups} country-years (placeholder or never-included pairs)')

# ---- B. forecast test, last window
TR_END, TE_LO, TE_HI = o.WIN[3]; TR = years <= TR_END; TE = (years >= TE_LO) & (years <= TE_HI)
Yt, Yl = o.diag_inputs(d, False); Ytp, Ylp = o.diag_inputs(d, True)
Yt_c, Yl_c = Yt.copy(), Yl.copy()
for t in range(TE_LO, TE_HI + 1):
    ti = t - 1991; k = t - 1990
    Yt_c[:, ti] = np.log1p(d.R[:, k, k] + EX[(t, t)]); Yl_c[:, ti] = np.log1p(d.R[:, k - 1, k] + EX[(t - 1, t)])
m = TE[None, :] & ~np.isnan(ON)
hid_rows = m & ((Yt != Ytp) | (Yl != Ylp)); ch_rows = m & ((Yt_c != Yt) | (Yl_c != Yl))
print(f'\n== B. last window: {int(m.sum())} at-risk rows, {int(ON[m].sum())} onsets')
print(f'   rows whose rule-based inputs differ from release 26.1: {int(hid_rows.sum())} (onset rows {int(ON[hid_rows].sum())}); rows the Candidate deaths change: {int(ch_rows.sum())} (onset rows {int(ON[ch_rows].sum())}); both: {int((hid_rows & ch_rows).sum())}')
N_ = d.N
for c_, t_ in zip(*np.where(hid_rows | (ch_rows & (ON == 1)))):
    t = 1991 + t_; k = t - 1990
    print(f'      {d.countries[c_]:24s} row {t} onset {int(ON[c_, t_])}: deaths in t: rule {d.R[c_, k, k]}, +candidate {int(d.R[c_, k, k] + EX[(t, t)][c_])}, release 26.1 {N_[c_, k]};  in t-1: rule {d.R[c_, k - 1, k]}, +candidate {int(d.R[c_, k - 1, k] + EX[(t - 1, t)][c_])}, release 26.1 {N_[c_, k - 1]}')
# false positives of the sensor: quiet rows where the Candidate adds deaths
quiet_added = ch_rows & (ON == 0); print(f'   quiet at-risk rows to which the Candidate deaths add something: {int(quiet_added.sum())} of {int((m & (ON == 0)).sum())}')

res = {}
sB, _ = o.logit_scores([d.since46, d.ever46], ON, TR)
F_rule = [d.since46, d.ever46, Yt, Yl]
sS, mdl = o.logit_scores(F_rule, ON, TR)
def score_with(mdl, cols): F = np.stack(cols, 2); return mdl.predict_proba(F.reshape(-1, F.shape[2]))[:, 1].reshape(C, T)
sC = score_with(mdl, [d.since46, d.ever46, Yt_c, Yl_c])
sP_same = score_with(mdl, [d.since46, d.ever46, Ytp, Ylp])                 # release-26.1 inputs through the model fitted on the rule-based record
sP, _ = o.logit_scores([d.since46, d.ever46, Ytp, Ylp], ON, TR)            # the published row: fitted and scored on release 26.1
# Tobit filter (package form), parameters on the vintage-2020 record; last two readings augmented by the Candidate deaths
Xs = o.standardize(d, TR); Yv, y0v = o.rec(d, TR_END); thp = o.fit_package(Xs, Yv, y0v, TR)
sT = np.full((C, T), np.nan); sTc = np.full((C, T), np.nan)
for t in range(TE_LO, TE_HI + 1):
    ti = t - 1991; Yv, y0v = o.rec(d, t)
    zf, Pf, mu = o.package_filter(thp, Xs, Yv, y0v, 'tkf', ti); sT[:, ti] = o.p_onset(thp, zf, Pf, mu[:, ti])
    Ya = Yv.copy(); Ya[:, ti] = Yt_c[:, ti]; Ya[:, ti - 1] = Yl_c[:, ti]
    zf, Pf, mu = o.package_filter(thp, Xs, Ya, y0v, 'tkf', ti); sTc[:, ti] = o.p_onset(thp, zf, Pf, mu[:, ti])
S = dict(B=sB, S_rule=sS, S_cand=sC, S_261_samefit=sP_same, S_261=sP, T_rule=sT, T_cand=sTc)
lab = dict(B='history alone', S_rule='history + small violence, rule-based real-time record', S_cand='  the same model, test inputs + Candidate deaths of pairs not yet included',
           S_261_samefit='  the same model, test inputs from release 26.1', S_261='history + small violence, fitted and scored on release 26.1 (published row)',
           T_rule='package Tobit filter, rule-based real-time record', T_cand='  the same filter, last two readings + Candidate deaths')
print(f"\n   {'model':82s} {'AUC':>6s} {'top tenth':>10s}")
for k_ in S:
    mt = o.metrics(S[k_], ON, TE); res[k_] = mt; print(f"   {lab[k_]:82s} {mt['auc']:.4f} {mt['top']:3d} of {mt['n_on']}")
pm = {k_: [o.pair_matrix(S[k_], ON, TE)] for k_ in S}
order = list(S); bs, sk = o.boot_mean_auc([pm[k_] for k_ in order], C, NBOOT); ix = {k_: i for i, k_ in enumerate(order)}
def dd(a, b, text):
    v = bs[:, ix[a]] - bs[:, ix[b]]; lo, hi = np.percentile(v, [2.5, 97.5]); res[f'{a}-{b}'] = dict(diff=res[a]['auc'] - res[b]['auc'], ci=[float(lo), float(hi)], share_pos=float((v > 0).mean()))
    print(f"   {text:82s} {res[a]['auc'] - res[b]['auc']:+.4f} ({lo:+.3f} to {hi:+.3f}), above zero in {100 * (v > 0).mean():.1f}% of {len(bs)} draws")
print()
dd('S_cand', 'S_rule', 'Candidate deaths added to the rule-based record (small-violence model)')
dd('S_261_samefit', 'S_rule', 'release 26.1 test inputs over the rule-based record, same fitted model')
dd('S_261_samefit', 'S_cand', 'release 26.1 test inputs over the Candidate-augmented record, same fitted model')
dd('S_261', 'S_rule', 'published row over the rule-based row')
dd('T_cand', 'T_rule', 'Candidate deaths added to the rule-based record (Tobit filter)')
dd('S_rule', 'B', 'small violence (rule-based) over history alone, this window')
dd('S_cand', 'B', 'small violence (rule-based + Candidate) over history alone, this window')
share = (res['S_cand']['auc'] - res['S_rule']['auc']) / (res['S_261_samefit']['auc'] - res['S_rule']['auc'])
print(f"\n   share of the AUC lost to the rule that the Candidate deaths restore, last window, same fitted model: {share:.2f}")
H.to_csv(f'{outdir}/candidate_events_hidden_pairs.csv', index=False)
json.dump(dict(hidden_pairs=len(H), hidden_deaths=int(H.complete.sum()), cand_any=int((H.candidate > 0).sum()), cand_deaths_min=int(np.minimum(H.candidate, H.complete).sum()), results=res, share_restored=float(share)), open(f'{outdir}/candidate_events_check.json', 'w'), indent=1)
