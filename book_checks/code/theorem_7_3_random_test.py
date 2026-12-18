"""Randomized test of the repaired Theorem 7.3 (containment certificate).
Random block trees (DC law), random balancing units, random flow- and level-type dependencies,
random cascades made only of the events the repaired hypothesis allows:
  - a line trips only after its own flow has changed; a line inside a block trips only if the block stays connected;
  - every other trip (a generator or load; any trip on a level) happens through a listed dependency;
  - balancing units stay in service.
Checks after every event that every changed flow lies on the list built by the repaired construction.
Also runs the PRINTED construction/hypothesis and the READER'S repair to count violations."""
import sys, random
import numpy as np
import networkx as nx

TOL = 1e-8


class Net:
    def __init__(self, rng, tag):
        nb = rng.randint(2, 6)
        self.nodes = []; self.block_of = {}; self.lines = []  # lines: (u, v, kind, blockid or None)
        self.blocks = []
        for b in range(nb):
            size = rng.choice([1, 1, 2, 3, 3, 4, 5])
            ns = [(tag, b, i) for i in range(size)]
            self.blocks.append(ns); self.nodes += ns
            for n in ns: self.block_of[n] = b
            if size == 2:
                self.lines += [(ns[0], ns[1], "in", b), (ns[0], ns[1], "in", b)]
            elif size >= 3:
                for i in range(size):
                    self.lines.append((ns[i], ns[(i + 1) % size], "in", b))
                for _ in range(rng.randint(0, size - 2)):
                    a, c = rng.sample(ns, 2)
                    self.lines.append((a, c, "in", b))
        self.tree = nx.Graph(); self.tree.add_nodes_from(range(nb))
        self.bridge_ids = {}
        for b in range(1, nb):
            j = rng.randrange(b)
            u = rng.choice(self.blocks[b]); v = rng.choice(self.blocks[j])
            self.lines.append((u, v, "bridge", None))
            self.tree.add_edge(b, j, line=len(self.lines) - 1)
            self.bridge_ids[len(self.lines) - 1] = (b, j)
        self.sus = [rng.uniform(0.5, 2.0) for _ in self.lines]
        k = rng.randint(1, max(1, len(self.nodes) // 3))
        self.units = set(rng.sample(self.nodes, k))
        self.ref = rng.choice(self.nodes)
        self.p0 = {n: (0.0 if n in self.units else rng.uniform(-1, 1)) for n in self.nodes}
        self.idx = {n: i for i, n in enumerate(self.nodes)}

    def unit_blocks(self):
        return {self.block_of[u] for u in self.units}

    def span(self, blocks):
        """smallest subtree of the block tree containing the given blocks (set of block ids)"""
        blocks = list(set(blocks))
        out = set(blocks)
        for a in blocks[1:]:
            out |= set(nx.shortest_path(self.tree, blocks[0], a))
        return out

    def solve(self, removed, p):
        """returns flows (nan if dead island), psi (None if not comparable), per-line; islands"""
        G = nx.MultiGraph(); G.add_nodes_from(self.nodes)
        for k, (u, v, kind, b) in enumerate(self.lines):
            if k not in removed: G.add_edge(u, v, key=k)
        flows = np.zeros(len(self.lines)); psi = {}
        dead_lines = set(); shifted_all = set()
        for comp in nx.connected_components(G):
            comp = list(comp); units = [n for n in comp if n in self.units]
            inj = {n: p[n] for n in comp}
            imb = sum(inj.values())
            if units:
                for u in units: inj[u] -= imb / len(units)
            elif abs(imb) > TOL:
                for k, (u, v, kind, b) in enumerate(self.lines):
                    if k not in removed and u in comp: dead_lines.add(k)
                shifted_all |= set(comp)
                continue
            ref = self.ref if self.ref in comp else comp[0]
            if self.ref not in comp: shifted_all |= set(comp)
            loc = {n: i for i, n in enumerate(comp)}
            L = np.zeros((len(comp), len(comp)))
            ks = [k for k, (u, v, kind, b) in enumerate(self.lines) if k not in removed and u in loc]
            for k in ks:
                u, v = self.lines[k][0], self.lines[k][1]
                s = self.sus[k]; i, j = loc[u], loc[v]
                L[i, i] += s; L[j, j] += s; L[i, j] -= s; L[j, i] -= s
            free = [i for n, i in loc.items() if n != ref]
            th = np.zeros(len(comp))
            if free:
                th[free] = np.linalg.solve(L[np.ix_(free, free)], np.array([inj[n] for n in comp])[free])
            for n, i in loc.items(): psi[n] = th[i]
            for k in ks:
                u, v = self.lines[k][0], self.lines[k][1]
                flows[k] = self.sus[k] * (th[loc[u]] - th[loc[v]])
        return flows, psi, dead_lines, shifted_all

    def block_connected(self, b, removed):
        ns = self.blocks[b]
        G = nx.MultiGraph(); G.add_nodes_from(ns)
        for k, (u, v, kind, bb) in enumerate(self.lines):
            if kind == "in" and bb == b and k not in removed: G.add_edge(u, v)
        return nx.is_connected(G)


def build_list(nets, deps, start, mode):
    """start: dict net-> set of blocks. mode in {'repaired','printed','reader'}; returns dict net->set(blocks)"""
    listed = {i: set(s) for i, s in start.items()}
    def bridges_listed(i):
        return [(a, b) for a, b in nets[i].tree.edges if a in listed[i] and b in listed[i]]
    def can_shift(i, node):
        net = nets[i]; path = nx.shortest_path(net.tree, net.block_of[net.ref], net.block_of[node])
        return any(b in listed[i] for b in path)
    changed = True
    while changed:
        before = {i: set(s) for i, s in listed.items()}
        for (typ, (si, skind, sobj), (ti, tkind, tobj)) in deps:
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
            if mode in ("reader","reader_fair"):   # for every block on the list add the span of the block and the balancing units
                for b in list(listed[i]):
                    listed[i] |= net.span({b} | net.unit_blocks())
            for (a, b) in bridges_listed(i):
                T = net.tree.copy(); T.remove_edge(a, b)
                for end in (a, b):
                    side = nx.node_connected_component(T, end)
                    ub = net.unit_blocks() & side
                    if ub: listed[i] |= net.span({end} | ub)
            if mode == "repaired":
                T = net.tree.copy(); T.remove_edges_from(bridges_listed(i))
                for comp in nx.connected_components(T):
                    if not (net.unit_blocks() & comp) and (comp & listed[i]) and len(bridges_listed(i)) > 0:
                        # an island that the loss of listed bridges would leave without a balancing unit
                        if any((a in comp) != (b in comp) for a, b in bridges_listed(i)):
                            listed[i] |= comp
        changed = before != listed
    return listed


def on_list(net, listed, k):
    u, v, kind, b = net.lines[k]
    if kind == "in": return b in listed
    a, c = net.bridge_ids[k]
    return a in listed and c in listed


def trial(seed, mode):
    rng = random.Random(seed)
    nets = {0: Net(rng, 0), 1: Net(rng, 1)}
    # dependencies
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
    # first failure in network 0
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

    def state():
        st = {}
        for i in nets:
            f, psi, dead, sh = nets[i].solve(removed[i], p[i])
            f0, psi0, _, _ = base[i]
            ch = set(k for k in range(len(nets[i].lines)) if k in removed[i] or k in dead or abs(f[k] - f0[k]) > TOL)
            flowch = set(k for k in range(len(nets[i].lines)) if k in dead or (k not in removed[i] and abs(f[k] - f0[k]) > TOL))
            lev = set(n for n in nets[i].nodes if n in sh or abs(psi.get(n, 0) - psi0[n]) > TOL)
            st[i] = (ch, flowch, lev, dead)
        return st
    st = state()
    start = {0: set(ff_blocks), 1: set()}
    for i in nets:   # the blocks in which the first failure changes flows
        for k in st[i][0]:
            u, v, kd, b = nets[i].lines[k]
            start[i] |= ({b} if kd == "in" else set(nets[i].bridge_ids[k]))
    if mode == "printed":
        start = {0: set(ff_blocks), 1: set()}     # 'start with the blocks of the first failure'
    listed = build_list(nets, deps, start, mode)
    fired = set()
    for step in range(40):
        st = state()
        for i in nets:
            for k in st[i][0]:
                if not on_list(nets[i], listed[i], k):
                    return ("VIOLATION", seed, step, i, nets[i].lines[k])
        events = []
        for i in nets:
            for k in st[i][1]:
                u, v, kd, b = nets[i].lines[k]
                if kd == "bridge": events.append(("trip", i, k))
                elif nets[i].block_connected(b, removed[i] | {k}): events.append(("trip", i, k))
                elif mode not in ("repaired","repaired_no_dead"): events.append(("trip", i, k))          # printed hypothesis allows a split
            if mode == "reader_fair":
                for k in st[i][1]:
                    for n in nets[i].lines[k][:2]:
                        if n not in nets[i].units and abs(p[i][n]) > 0: events.append(("gen", i, n))
            if mode in ("printed","reader"):
                # printed hypothesis: an element trips after its own flow OR LEVEL has changed, generators and loads included
                for n in st[i][2]:
                    if n not in nets[i].units and abs(p[i][n]) > 0: events.append(("gen", i, n))
                    for k, l in enumerate(nets[i].lines):
                        if k not in removed[i] and n in (l[0], l[1]): events.append(("trip", i, k))
        for d, (typ, (si, sk, so), (ti, tk, to)) in enumerate(deps):
            if d in fired: continue
            src = (so in st[si][0]) if typ == "flow" else (so in st[si][2])
            if src: events.append(("dep", d))
        if not events: break
        ev = rng.choice(events)
        if ev[0] == "trip": removed[ev[1]].add(ev[2])
        elif ev[0] == "gen": p[ev[1]][ev[2]] = 0.0
        else:
            typ, src, (ti, tk, to) = deps[ev[1]]; fired.add(ev[1])
            if tk == "node": p[ti][to] = 0.0
            else:
                u, v, kd, b = nets[ti].lines[to]
                if kd == "bridge" or nets[ti].block_connected(b, removed[ti] | {to}) or mode not in ("repaired","repaired_no_dead"):
                    removed[ti].add(to)
    return ("ok", sum(len(s) for s in listed.values()), sum(len(n.blocks) for n in nets.values()))


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    for mode in ("repaired", "repaired_no_dead", "reader_fair"):
        viol = 0; ran = 0; first = None; frac = []
        for s in range(N):
            r = trial(s, mode)
            if r is None: continue
            ran += 1
            if r[0] == "VIOLATION":
                viol += 1
                if first is None: first = r
            else:
                frac.append(r[1] / r[2])
        print("%-9s trials %d  violations %d  first: %s  mean share of blocks listed (clean runs) %.2f" % (mode, ran, viol, first, np.mean(frac) if frac else float('nan')))
