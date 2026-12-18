"""Candidate 4. A containment certificate with probabilities (Proposition 7.2), tested on the random networks of the earlier
checker (theorem_7_3_random_test.py: two networks of 2-6 blocks, DC law, random balancing units, up to five dependencies).

Arming model: before the event each bridge is 'armed' (it opens once its flow changes) with probability q and each dependency is
'armed' (it acts once its source changes) with probability r, independently. Lines inside blocks may trip whenever the theorem
allows. A bridge removed by the first failure, or tripped as the target of an armed dependency, counts as armed.

L(a): the list of Theorem 7.3 built from the armed devices only (rules C1 for armed dependencies, C2 and C3 for armed listed bridges).
Claims tested:
 (i)   pathwise validity: in a cascade in which only armed devices act, every changed flow is on L(a)        -> count violations
 (ii)  monotone: L(a) is contained in the worst-case list L(all armed)                                      -> count failures
 (iii) the share of blocks listed, worst case against armed (expected size of the probabilistic list)
 (iv)  bound: frequency with which a block is actually touched  <=  frequency with which it is on L(a)
Usage: python3 book_checks/code/probabilistic_certificate.py [N [q r]]   (default: 4000 seeds, seven settings of q and r)
"""
import sys, random
import numpy as np, networkx as nx
import theorem_7_3_random_test as T
TOL = T.TOL

def build_list_armed(nets, deps, start, armed_dep, armed_br):
    listed = {i: set(s) for i, s in start.items()}
    def bl(i):
        net = nets[i]
        return [(a, b) for a, b, dat in net.tree.edges(data=True) if a in listed[i] and b in listed[i] and dat["line"] in armed_br[i]]
    def can_shift(i, node):
        net = nets[i]; path = nx.shortest_path(net.tree, net.block_of[net.ref], net.block_of[node])
        return any(b in listed[i] for b in path)
    changed = True
    while changed:
        before = {i: set(s) for i, s in listed.items()}
        for d, (typ, (si, skind, sobj), (ti, tkind, tobj)) in enumerate(deps):
            if d not in armed_dep: continue
            net_s = nets[si]
            if typ == "flow":
                u, v, kind, b = net_s.lines[sobj]
                src_on = (b in listed[si]) if kind == "in" else (net_s.bridge_ids[sobj][0] in listed[si] and net_s.bridge_ids[sobj][1] in listed[si])
            else:
                src_on = can_shift(si, sobj)
            if not src_on: continue
            net_t = nets[ti]
            if tkind == "node": tb = {net_t.block_of[tobj]}
            else:
                u, v, kind, b = net_t.lines[tobj]
                tb = {b} if kind == "in" else set(net_t.bridge_ids[tobj])
            listed[ti] |= net_t.span(tb | net_t.unit_blocks())
        for i, net in nets.items():
            for (a, b) in bl(i):
                Tr = net.tree.copy(); Tr.remove_edge(a, b)
                for end in (a, b):
                    side = nx.node_connected_component(Tr, end)
                    ub = net.unit_blocks() & side
                    if ub: listed[i] |= net.span({end} | ub)
            Tr = net.tree.copy(); B = bl(i); Tr.remove_edges_from(B)
            for comp in nx.connected_components(Tr):
                if not (net.unit_blocks() & comp) and (comp & listed[i]) and B:
                    if any((a in comp) != (b in comp) for a, b in B):
                        listed[i] |= comp
        changed = before != listed
    return listed

def setup(seed):
    """same random draw as the original trial(): networks, dependencies, first failure"""
    rng = random.Random(seed)
    nets = {0: T.Net(rng, 0), 1: T.Net(rng, 1)}
    deps = []
    for _ in range(rng.randint(0, 5)):
        si = rng.choice([0, 1]); ti = rng.choice([0, 1])
        typ = rng.choice(["flow", "level"])
        if typ == "flow":
            if not nets[si].lines: continue
            src = (si, "line", rng.randrange(len(nets[si].lines)))
        else:
            src = (si, "node", rng.choice(nets[si].nodes))
        if rng.random() < 0.7:
            cand = [n for n in nets[ti].nodes if n not in nets[ti].units]
            if not cand: continue
            tgt = (ti, "node", rng.choice(cand))
        else:
            if not nets[ti].lines: continue
            tgt = (ti, "line", rng.randrange(len(nets[ti].lines)))
        deps.append((typ, src, tgt))
    removed = {0: set(), 1: set()}; p = {i: dict(nets[i].p0) for i in nets}
    base = {i: nets[i].solve(set(), p[i]) for i in nets}
    net = nets[0]; ff_blocks = set()
    kind = rng.choice(["lines", "lines", "bridge", "unit", "mixed"])
    if kind in ("lines", "mixed"):
        inl = [k for k, l in enumerate(net.lines) if l[2] == "in"]
        rng.shuffle(inl)
        for k in inl[: rng.randint(1, 2)]:
            b = net.lines[k][3]
            if net.block_connected(b, removed[0] | {k}):
                removed[0].add(k); ff_blocks.add(b)
    if kind in ("bridge", "mixed") and net.bridge_ids:
        k = rng.choice(list(net.bridge_ids)); removed[0].add(k); ff_blocks |= set(net.bridge_ids[k])
    if kind in ("unit", "mixed"):
        cand = [n for n in net.nodes if n not in net.units]
        if cand:
            n = rng.choice(cand); p[0][n] = 0.0; ff_blocks.add(net.block_of[n])
    if not ff_blocks: return None
    return rng, nets, deps, removed, p, base, ff_blocks

def state(nets, removed, p, base):
    st = {}
    for i in nets:
        f, psi, dead, sh = nets[i].solve(removed[i], p[i])
        f0, psi0, _, _ = base[i]
        ch = set(k for k in range(len(nets[i].lines)) if k in removed[i] or k in dead or abs(f[k] - f0[k]) > TOL)
        flowch = set(k for k in range(len(nets[i].lines)) if k in dead or (k not in removed[i] and abs(f[k] - f0[k]) > TOL))
        lev = set(n for n in nets[i].nodes if n in sh or abs(psi.get(n, 0) - psi0[n]) > TOL)
        st[i] = (ch, flowch, lev, dead)
    return st

def blocks_of(net, k):
    u, v, kd, b = net.lines[k]
    return {b} if kd == "in" else set(net.bridge_ids[k])

def arming(nets, deps, removed0, q, r, arng):
    armed_dep = set(d for d in range(len(deps)) if arng.random() < r)
    armed_br = {i: set(k for k in nets[i].bridge_ids if arng.random() < q) for i in nets}
    for i in nets: armed_br[i] |= (set(removed0[i]) & set(nets[i].bridge_ids))        # bridges the first failure removed
    for d in armed_dep:                                                                # bridges tripped by an armed dependency
        typ, src, (ti, tk, to) = deps[d]
        if tk == "line" and to in nets[ti].bridge_ids: armed_br[ti].add(to)
    return armed_dep, armed_br

def trial(seed, q, r, aseed=0):
    s = setup(seed)
    if s is None: return None
    rng, nets, deps, removed, p, base, ff_blocks = s
    arng = random.Random(1000003 * seed + aseed)
    removed0 = {i: set(removed[i]) for i in nets}
    armed_dep, armed_br = arming(nets, deps, removed0, q, r, arng)
    st = state(nets, removed, p, base)
    start = {0: set(ff_blocks), 1: set()}
    for i in nets:
        for k in st[i][0]: start[i] |= blocks_of(nets[i], k)
    L = build_list_armed(nets, deps, start, armed_dep, armed_br)
    all_dep = set(range(len(deps))); all_br = {i: set(nets[i].bridge_ids) for i in nets}
    Lw = build_list_armed(nets, deps, start, all_dep, all_br)                           # worst case: everything armed
    mono = all(L[i] <= Lw[i] for i in nets)
    fired = set(); touched = {i: set() for i in nets}; viol = None
    for stp in range(40):
        st = state(nets, removed, p, base)
        for i in nets:
            for k in st[i][0]:
                touched[i] |= blocks_of(nets[i], k)
                if not T.on_list(nets[i], L[i], k) and viol is None: viol = (seed, stp, i, nets[i].lines[k])
        if viol: break
        events = []
        for i in nets:
            for k in st[i][1]:
                u, v, kd, b = nets[i].lines[k]
                if kd == "bridge":
                    if k in armed_br[i]: events.append(("trip", i, k))                 # a bridge trips only if armed
                elif nets[i].block_connected(b, removed[i] | {k}): events.append(("trip", i, k))
        for d, (typ, (si, sk, so), (ti, tk, to)) in enumerate(deps):
            if d in fired or d not in armed_dep: continue
            src = (so in st[si][0]) if typ == "flow" else (so in st[si][2])
            if src: events.append(("dep", d))
        if not events: break
        ev = rng.choice(events)
        if ev[0] == "trip": removed[ev[1]].add(ev[2])
        else:
            typ, src, (ti, tk, to) = deps[ev[1]]; fired.add(ev[1])
            if tk == "node": p[ti][to] = 0.0
            else:
                u, v, kd, b = nets[ti].lines[to]
                if kd == "bridge" or nets[ti].block_connected(b, removed[ti] | {to}): removed[ti].add(to)
    nb = sum(len(n.blocks) for n in nets.values())
    return dict(viol=viol, mono=mono, nb=nb, L=sum(len(x) for x in L.values()), Lw=sum(len(x) for x in Lw.values()),
                touched=sum(len(x) for x in touched.values()), start=sum(len(x) for x in start.values()),
                touched_sets=touched, L_sets=L, Lw_sets=Lw)

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    grid = [(1.0, 1.0), (0.5, 0.5), (0.2, 0.2), (0.1, 0.1), (0.2, 1.0), (1.0, 0.2), (0.0, 0.0)]
    if len(sys.argv) > 3: grid = [(float(sys.argv[2]), float(sys.argv[3]))]
    print("q = probability a bridge is armed, r = probability a dependency is armed; %d seeds" % N)
    print("   q     r   cascades  violations  not-monotone  share listed: worst case | armed list | first-failure blocks | actually touched   blocks on worst-case list but outside armed list")
    for q, r in grid:
        ran = viol = nm = 0; sl = []; slw = []; st0 = []; stt = []
        on_list_touched = 0; listed_blocks = 0
        for sd in range(N):
            o = trial(sd, q, r)
            if o is None: continue
            ran += 1; viol += o["viol"] is not None; nm += not o["mono"]
            sl.append(o["L"] / o["nb"]); slw.append(o["Lw"] / o["nb"]); st0.append(o["start"] / o["nb"]); stt.append(o["touched"] / o["nb"])
        print("  %.1f   %.1f   %6d     %5d        %5d            %.3f     |   %.3f    |      %.3f           |    %.3f              %.3f" % (
            q, r, ran, viol, nm, np.mean(slw), np.mean(sl), np.mean(st0), np.mean(stt), np.mean(slw) - np.mean(sl)))
