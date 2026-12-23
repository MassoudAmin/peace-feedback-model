"""A reserve spread along a pipe. Friction-dominated isothermal flow: A/c^2 dp/dt = -dq/dx, d(p^2)/dx = -K q|q|, K = f c^2/(D A^2).
At t=0 the supply at the inlet falls from Q to s; the plant at x=L keeps drawing Q while its gate pressure stays at or above pm.
T = time to reach pm at the gate, from the partial differential equation, against the lumped time of equation (22.3) and the two bounds."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.integrate import solve_ivp
def setup(L, D, f, c, p0, pm, Q):
    A = np.pi * D ** 2 / 4; K = f * c ** 2 / (D * A ** 2); return A, K
def pack(L, A, c, K, pend, q):                                              # gas in the pipe in steady flow q delivered at pressure pend
    if q == 0: return A * L * pend / c ** 2
    return A / c ** 2 * 2 / (3 * K * q * q) * ((pend ** 2 + K * q * q * L) ** 1.5 - pend ** 3)
def pde(L, A, c, K, p0, pm, Q, s, n=400, keep=False, tmax=None):
    dx = L / n; x = (np.arange(n) + .5) * dx; p = np.sqrt(p0 ** 2 - K * Q * Q * x)
    gate = lambda pl: np.sqrt(np.maximum(pl ** 2 - K * Q * Q * dx / 2, 0))
    def rhs(t, p):
        g = (p[:-1] ** 2 - p[1:] ** 2) / (K * dx); q = np.empty(n + 1); q[0] = s; q[-1] = Q; q[1:-1] = np.sign(g) * np.sqrt(np.abs(g) + 1e-12); return -c ** 2 / A * np.diff(q) / dx
    ev = lambda t, p: gate(p[-1]) - pm
    ev.terminal = True; ev.direction = -1; from scipy.sparse import diags
    r = solve_ivp(rhs, [0, tmax], p, method='BDF', events=ev, rtol=1e-7, atol=1., jac_sparsity=diags([1, 1, 1], [-1, 0, 1], shape=(n, n)), dense_output=keep); return r.t_events[0][0], r, x, gate
bar = 1e5
def case(L, D, f, c, p0, pm, Q, s, show=True, n=400):
    A, K = setup(L, D, f, c, p0, pm, Q); pL = np.sqrt(p0 ** 2 - K * Q * Q * L); R0 = pack(L, A, c, K, pL, Q); lo = (R0 - pack(L, A, c, K, pm, Q)) / (Q - s); hi = (R0 - pack(L, A, c, K, pm, s)) / (Q - s); lump = (R0 - pack(L, A, c, K, pm, 0)) / (Q - s)
    T, r, x, gate = pde(L, A, c, K, p0, pm, Q, s, n=n, keep=show, tmax=hi * 1.2 + 10)
    if show:
        tt = np.linspace(0, T, 4001); g = np.array([gate(r.sol(t)[-1]) for t in tt]); i1 = np.argmax(g < .99 * pL)
        print(f'L {L/1e3:.0f} km D {D} m, inlet {p0/bar:.0f} bar, gate {pL/bar:.1f} bar, floor {pm/bar:.0f} bar, flow {Q:.0f} kg/s, supply after loss {s:.0f} kg/s; gas in pipe {R0/1e3:.0f} t')
        print(f'   one-tank time (22.3) with the pipe at the floor pressure throughout {lump/3600:.2f} h; bounds {lo/3600:.2f} to {hi/3600:.2f} h; partial differential equation {T/3600:.2f} h; gas left in the pipe {pack_from(r, T, A, c, L)/1e3:.0f} t against {pack(L,A,c,K,pm,0)/1e3:.0f} t at the floor; gate pressure has fallen 1 percent after {tt[i1]/60:.0f} min')
        np.savez(f'pipe_case_{round(100*s/Q)}.npz', t=tt, g=g, x=x, P=np.array([r.sol(t) for t in np.linspace(0, T, 5)]), lo=lo, hi=hi, lump=lump, T=T, pm=pm, p0=p0, pL=pL)
    return lump, lo, hi, T
def pack_from(r, T, A, c, L): p = r.sol(T); return A / c ** 2 * p.mean() * L
if __name__ == '__main__':
    c = 350.
    for s in (.6, .3, 0.): case(160e3, .6, .011, c, 60 * bar, 35 * bar, 70., s * 70.)
    for n in (100, 200, 400, 800): print('   grid', n, round(case(160e3, .6, .011, c, 60 * bar, 35 * bar, 70., 42., False, n)[3] / 3600, 4), end='')
    print(); rng = np.random.default_rng(1); bad = 0; R = []
    while len(R) < 300:
        L, D, f, p0, pm = rng.uniform(30e3, 300e3), rng.uniform(.3, 1.2), rng.uniform(.008, .02), rng.uniform(45, 90) * bar, rng.uniform(20, 40) * bar; A, K = setup(L, D, f, c, p0, pm, 1); Qm = np.sqrt((p0 ** 2 - pm ** 2) / (K * L)); Q = Qm * rng.uniform(.3, .95); s = Q * rng.uniform(0, .9)
        o = case(L, D, f, c, p0, pm, Q, s, False, 200); R.append(o); bad += not (o[1] * .999 <= o[3] <= o[2] * 1.001)
    R = np.array(R); print(f'300 random pipes: outside the bounds {bad}; one-tank time over true time, median {np.median(R[:,0]/R[:,3]):.2f}, tenth to ninetieth percentile {np.percentile(R[:,0]/R[:,3],10):.2f} to {np.percentile(R[:,0]/R[:,3],90):.2f}, largest {np.max(R[:,0]/R[:,3]):.1f}; upper bound over true time, median {np.median(R[:,2]/R[:,3]):.2f}; lower bound over true, median {np.median(R[:,1]/R[:,3]):.2f}')
