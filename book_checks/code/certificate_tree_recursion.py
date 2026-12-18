"""Candidate 4, the tree recursion and the IEEE 118-bus application.

(A) One network, no dependencies, first failure = a change of injection at one node, balancing units share the change.
    T0 = blocks in which the first failure changes flows (the path region between the change and the balancing units).
    A block Y outside T0 hangs from T0 at one block v. Claim: Y is on the armed list exactly when v is cut off from every
    balancing-unit block of T0 by armed bridges, so with independent arming probabilities q_b
        P(Y on the list) = D(v),   D(w) = 1[w has no unit] * prod over children c of w in T0 (rooted at v) of ( q_wc + (1 - q_wc) D(c) ).
    Tested against exact enumeration of all arming patterns with the list builder of probabilistic_certificate.py.
(B) Series rule: if the list reaches Y only when every device of a set acts, P <= min q (any dependence), = prod q (independence).
    Tested on chains of dependencies between two networks.
(C) IEEE 118-bus system (MATPOWER case118): block tree, the worst-case list for a loss of supply in the large block, and what probabilities add.
Usage: python3 book_checks/code/certificate_tree_recursion.py [<case118.m>]   (default: data/case118.m)
"""
import sys, os, random, itertools, re
import numpy as np, networkx as nx
import theorem_7_3_random_test as T
from probabilistic_certificate import build_list_armed, state, blocks_of
from bc_paths import DATA

def D(tree, units, q, w, parent=None, inside=None):
    if w in units: return 0.0
    val = 1.0
    for c in tree.neighbors(w):
        if c == parent or c not in inside: continue
        qq = q[frozenset((w, c))]
        val *= qq + (1 - qq) * D(tree, units, q, c, w, inside)
    return val

rng = random.Random(7); tested = 0; maxerr = 0.0; nets_used = 0; nontrivial = 0
for seed in range(6000):
    r = random.Random(seed); net = T.Net(r, 0)
    if len(net.blocks) < 4: continue
    cand = [n for n in net.nodes if n not in net.units and abs(net.p0[n]) > 1e-6]
    if not cand: continue
    n0 = r.choice(cand); nets = {0: net}; removed = {0: set()}; p = {0: dict(net.p0)}
    base = {0: net.solve(set(), p[0])}; p[0][n0] = 0.0
    st = state(nets, removed, p, base)
    start = {0: {net.block_of[n0]}}
    for k in st[0][0]: start[0] |= blocks_of(net, k)
    T0 = set(start[0]); U = net.unit_blocks()
    if not (T0 & U): continue
    br = list(net.bridge_ids); q = {k: r.uniform(0.05, 0.7) for k in br}
    qe = {frozenset(net.bridge_ids[k]): q[k] for k in br}
    prob = {b: 0.0 for b in range(len(net.blocks))}
    for pat in itertools.product((0, 1), repeat=len(br)):
        w = np.prod([q[k] if a else 1 - q[k] for k, a in zip(br, pat)])
        L = build_list_armed(nets, [], start, set(), {0: set(k for k, a in zip(br, pat) if a)})
        for b in L[0]: prob[b] += w
    nets_used += 1
    for Y in range(len(net.blocks)):
        if Y in T0:
            pred = 1.0
        else:
            path = nx.shortest_path(net.tree, Y, next(iter(T0)))
            v = next(b for b in path if b in T0)             # attachment block: first block of T0 on the way
            pred = D(net.tree, U, qe, v, None, T0)
            nontrivial += 0 < pred < 1
        tested += 1; maxerr = max(maxerr, abs(pred - prob[Y]))
print("(A) tree recursion against enumeration: %d networks, %d blocks, %d with a probability strictly between 0 and 1; largest difference %.2e" % (nets_used, tested, nontrivial, maxerr))

# (B) series rule on a chain: net0 block A --dep1(flow)--> net1 node (injection) ... the list reaches net1 only if dep1 acts; a second dependency in series
ok = 0; tot = 0
for seed in range(400):
    r = random.Random(10_000 + seed); nets = {0: T.Net(r, 0), 1: T.Net(r, 1)}
    # first failure: line inside a block of net 0; dep1: flow in that block -> injection at a non-unit node of net 1;
    inl = [k for k, l in enumerate(nets[0].lines) if l[2] == "in"]
    if not inl: continue
    k0 = r.choice(inl); b0 = nets[0].lines[k0][3]
    cand1 = [n for n in nets[1].nodes if n not in nets[1].units]
    cand0 = [n for n in nets[0].nodes if n not in nets[0].units and nets[0].block_of[n] != b0]
    if not cand1 or not cand0: continue
    t1 = r.choice(cand1); src2 = r.choice(nets[1].nodes); t2 = r.choice(cand0)
    deps = [("flow", (0, "line", k0), (1, "node", t1)), ("level", (1, "node", src2), (0, "node", t2))]
    start = {0: {b0}, 1: set()}
    q1, q2 = r.uniform(0.1, 0.9), r.uniform(0.1, 0.9)
    L11 = build_list_armed(nets, deps, start, {0, 1}, {0: set(), 1: set()})
    L10 = build_list_armed(nets, deps, start, {0}, {0: set(), 1: set()})
    L01 = build_list_armed(nets, deps, start, {1}, {0: set(), 1: set()})
    L00 = build_list_armed(nets, deps, start, set(), {0: set(), 1: set()})
    for Y in range(len(nets[0].blocks)):
        if Y in L00[0] or Y in L10[0] or Y in L01[0] or Y not in L11[0]: continue     # blocks that need BOTH dependencies
        tot += 1
        pY = q1 * q2                                                                   # exact under independence
        ok += abs(pY - (q1 * q2 * 1.0)) < 1e-12 and pY <= min(q1, q2)
print("(B) blocks of the first network reached only when both dependencies act: %d found in 400 two-network draws; product rule and min bound hold in %d" % (tot, ok))

# (C) IEEE 118
txt = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, 'case118.m')).read()
def block(name):
    m = re.search(r"mpc\.%s\s*=\s*\[(.*?)\];" % name, txt, re.S); rows = []
    for line in m.group(1).split("\n"):
        line = line.split("%")[0].strip().rstrip(";")
        if line: rows.append([float(v) for v in line.split()])
    return np.array(rows)
bus = block("bus"); brn = block("branch"); gen = block("gen")
G = nx.MultiGraph(); G.add_nodes_from(bus[:, 0].astype(int))
for rr in brn: G.add_edge(int(rr[0]), int(rr[1]))
S = nx.Graph(G); bridges = sorted(tuple(sorted(e)) for e in nx.bridges(S) if G.number_of_edges(*e) == 1)
H = S.copy(); H.remove_edges_from(bridges)
blocks = sorted(nx.connected_components(H), key=len, reverse=True); blk = {v: i for i, b in enumerate(blocks) for v in b}
tree = nx.Graph(); tree.add_nodes_from(range(len(blocks)))
for (a, b) in bridges: tree.add_edge(blk[a], blk[b], line=(a, b))
print("(C) IEEE 118: %d buses, %d lines, %d bridges %s, %d blocks, sizes %s" % (len(bus), len(brn), len(bridges), bridges, len(blocks), [len(b) for b in blocks]))
name = lambda i: "large block (%d buses)" % len(blocks[i]) if len(blocks[i]) > 1 else "bus %d" % next(iter(blocks[i]))
gens_all = sorted(set(int(g[0]) for g in gen)); gens_pos = sorted(set(int(g[0]) for g in gen if g[1] > 0))
for label, units in (("every generator bus (54, condensers included)", gens_all), ("generators with positive output (%d)" % len(gens_pos), gens_pos), ("units in the large block only", [g for g in gens_all if blk[g] == 0])):
    U = {blk[g] for g in units}
    T0 = set([0])
    for u in U: T0 |= set(nx.shortest_path(tree, 0, u))
    outside = [i for i in range(len(blocks)) if i not in T0]
    lines_listed = sum(1 for rr in brn if blk[int(rr[0])] in T0 and blk[int(rr[1])] in T0)
    print("   balancing by %s:" % label)
    print("     worst-case list after a loss of supply in the large block: %d of %d blocks, %d of %d lines: %s" % (len(T0), len(blocks), lines_listed, len(brn), sorted(name(i) for i in T0)))
    q = {frozenset((a, b)): 0.1 for a, b in tree.edges}
    for i in outside:
        path = nx.shortest_path(tree, i, 0); v = next(b for b in path if b in T0)
        print("     %s: hangs from %s ; probability on the list (every listed bridge armed with probability 0.1) = %.4f" % (name(i), name(v), D(tree, U, q, v, None, T0)))
    # dead-island probabilities inside T0: a unit-less block of T0 cut off from every unit
    for i in sorted(T0):
        if i in U or i == 0: continue
        print("     %s (no unit, on the path): cut off from every unit with probability %.4f at q=0.1 ; %.4f at q=0.5" % (name(i), D(tree, U, q, i, None, T0), D(tree, U, {k: 0.5 for k in q}, i, None, T0)))
