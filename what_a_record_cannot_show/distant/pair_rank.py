"""Where one pair of states stood at the end of 2013 among the distant pairs (no land border, more than 400 miles of water): by the distance between
their borders, and by all their ties. Reads scores.pkl, which dyad_forecast.py writes. Give the Correlates of War codes of the two states:

    python distant/pair_rank.py 2 630 630 666"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sys, pandas as pd
S = pd.read_pickle('scores.pkl'); S = S[S.far & (S.year == 2013)]; c = [int(x) for x in sys.argv[1:]] or [2, 630, 630, 666]
for a, b in zip(c[::2], c[1::2]):
    r = S[(S.ccode1 == min(a, b)) & (S.ccode2 == max(a, b))]
    if r.empty: print(f'{a} and {b}: not in the list of distant pairs'); continue
    print(f'{a} and {b}, of {len(S)} distant pairs:', ', '.join(f'{l} {int((S[k] > r[k].iloc[0]).sum()) + 1}' for l, k in (('by distance', 'map'), ('by ties', 'map + reach + commitments + past disputes'))))
