"""
package_scores_realtime.py - run the package's own code/state_estimators.py, unchanged, on a copy of the package whose
panel2.csv holds the real-time death series (book_checks/work/realtime_pkg, built by make_realtime_panel2.py),
and keep every estimator's onset score for each of the four windows (the package script prints only the metrics).
The script body is executed in a dictionary; in FAST mode it ends with sys.exit(0), and the dictionary then
still holds the scores.

Usage:  python3 book_checks/code/make_realtime_panel2.py
        python3 book_checks/code/package_scores_realtime.py [<out_npz>]
        (default: book_checks/outputs/package_scores_realtime.npz; about three minutes on two cores)
"""
import sys, os, io, contextlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bc_paths import ROOT, OUT, WORK
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, 'package_scores_realtime.npz')
out_abs = os.path.abspath(out); src_path = os.path.abspath(os.path.join(ROOT, 'code', 'state_estimators.py'))
os.chdir(os.path.join(WORK, 'realtime_pkg'))        # the package code reads panels/panel2.csv from the current folder
WIN = [(2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2020, 2021, 2024)]
src = open(src_path).read(); code = compile(src, 'code/state_estimators.py', 'exec')
save = {}; names = None
for wi, (tr, lo, hi) in enumerate(WIN):
    os.environ.update(TR_END=str(tr), TE_LO=str(lo), TE_HI=str(hi), FAST='1'); os.environ.pop('DUMP', None)
    ns = {'__name__': '__main__'}; buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): exec(code, ns)
    except SystemExit:
        pass
    sc = ns['scores']; names = list(sc.keys())
    for k, nm in enumerate(names): save[f'w{wi}_{k}'] = np.asarray(sc[nm]['p25'], float)
    tab = [l for l in buf.getvalue().splitlines() if l[:8] in ('Logistic', 'Tobit Ka', 'Kalman f', 'Ensemble')]
    print(f'window {lo}-{hi}:'); [print('   ', l[:110]) for l in tab]; sys.stdout.flush()
save['names'] = np.array(names); save['ON'] = ns['ON']
np.savez_compressed(out_abs, **save); print('written', out)
