# SPDX-License-Identifier: MIT  (code only; see CREDITS.md for the scored matrices)
"""Compare the regions assigned in the 2006 Galvin report with later public records.

Reads data/benchmark_2005_scores_against_record.csv. Python 3, no other packages.
A pair of elements from two different regions agrees with the report when the element
from the earlier region (foundation, then feeder, synergy, application) has the larger
share today. The program counts the pairs that agree, and counts how many of all possible
assignments of the same regions to the same elements would agree at least as well.
"""
import csv, os
from itertools import combinations, permutations

ORDER = {"Foundation": 0, "Feeder": 1, "Synergy": 2, "Application": 3, "Pre-production": 4}
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, "data", "benchmark_2005_scores_against_record.csv"), encoding="utf-8")))
measured = [r for r in rows if r["latest_percent"]]

def pairs(regions, shares):
    agree, against = 0, []
    for i, j in combinations(range(len(regions)), 2):
        if regions[i] == regions[j]:
            continue
        s = (ORDER[regions[i]] - ORDER[regions[j]]) * (shares[i] - shares[j])
        if s < 0:
            agree += 1
        elif s > 0:
            against.append((i, j))
    return agree, against

def report(title, sel):
    names = [r["element"] for r in sel]
    regions = [r["region_in_2006_report"] for r in sel]
    shares = [float(r["latest_percent"]) for r in sel]
    agree, against = pairs(regions, shares)
    arrangements = set(permutations(regions)) if len(sel) <= 8 else None
    if arrangements is None:                      # ten elements: enumerate without repeats
        arrangements = set()
        def fill(left, done):
            if not left:
                arrangements.add(tuple(done)); return
            for x in set(left):
                rest = list(left); rest.remove(x); fill(rest, done + [x])
        fill(regions, [])
    better = sum(pairs(a, shares)[0] >= agree for a in arrangements)
    print(title)
    print(f"  elements {len(sel)}; pairs from different regions that agree {agree}, against {len(against)}")
    print(f"  random assignments that agree at least as well: {better} of {len(arrangements)} ({better/len(arrangements):.3f})")
    print("  pairs against:", "; ".join(f"{names[i]} / {names[j]}" for i, j in against) or "none")

print(f"{len(rows)} elements, {len(measured)} with a public national measure\n")
for r in measured:
    print(f"{r['element']:24s}{r['region_in_2006_report']:13s}{float(r['latest_percent']):6.1f}%  {r['latest_year']}  {r['public_measure']}")
print()
report("All ten measured elements", measured)
report("Without the two indirect measures (computers, home broadband)", [r for r in measured if r["match_of_measure_to_element"] != "indirect"])
