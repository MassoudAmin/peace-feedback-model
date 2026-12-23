"""Run the scripts and compare what they print with the output recorded for the book.

    python run_all.py          the numbers and the four figures (about two minutes)
    python run_all.py scan     the scan behind the teaching values as well (about 20 minutes more on one core)

New output goes to run/. A number counts as the same when it agrees to the last printed digit, give or take one."""
import os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('run', exist_ok=True)
todo = ['book_numbers.py', 'figures.py'] + (['scan.py'] if 'scan' in sys.argv[1:] else [])
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?')

def compare(new, old):
    a, b = NUM.findall(new), NUM.findall(old)
    if NUM.sub('#', new).split() != NUM.sub('#', old).split() or len(a) != len(b): return None, len(b)
    unit = lambda s: 10.0 ** -len(s.split('.')[1]) if '.' in s and 'e' not in s else (1.0 if 'e' not in s else abs(float(s)) * .01)
    return sum(abs(float(x) - float(y)) > 1.01 * max(unit(x), unit(y)) if '.' in y or '.' in x else x != y for x, y in zip(a, b)), len(b)

bad = 0
for s in todo:
    t = time.time(); r = subprocess.run([sys.executable, s], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}); t = time.time() - t
    out = 'run/' + s[:-3] + '_output.txt'; open(out, 'w', encoding='utf-8').write(r.stdout)
    if r.returncode: bad += 1; print(f'{s:18s} {t:5.0f} s  STOPPED: {(r.stderr.strip().splitlines() or ["?"])[-1][:150]}', flush=True); continue
    rec = s[:-3] + '_output.txt'
    if not os.path.exists(rec): print(f'{s:18s} {t:5.0f} s  finished', flush=True); continue
    d, n = compare(r.stdout, open(rec, encoding='utf-8').read())
    if d is None: bad += 1; print(f'{s:18s} {t:5.0f} s  the lines differ from the recorded output; compare {out} with {rec}', flush=True)
    else: bad += d > 0; print(f'{s:18s} {t:5.0f} s  {n} numbers, {d} different' if d else f'{s:18s} {t:5.0f} s  {n} numbers, all the same', flush=True)
print('done' if not bad else f'done; {bad} script(s) to look at'); sys.exit(bool(bad))
