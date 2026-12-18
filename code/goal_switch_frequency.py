"""Candidate 1 applied to the book's own frequency example (Chapter 4 worked example; Figure 21.5).
A 50,000 MW system with inertia constant H loses 1,500 MW. Present goal: follow the schedule (no fast response).
New goal: arrest the fall above the 59.4 Hz load-shedding threshold with governors and fast reserve that replace
the lost power with a time constant Tr = 2 s. The new controller first acts tau = tau_d + tau_a seconds after the loss.
    df/dt = -(f0/(2 H S)) (dP - Pr),   dPr/dt = (dP - Pr)/Tr  from the hand-over on.
Kernel of the new goal for this deficit: the frequencies from which the response still arrests the fall at or above 59.4 Hz,
    f >= 59.4 + s*Tr,  s = f0 dP/(2 H S)  (the fall after hand-over is s*Tr).
Proposition 15.1: the switch keeps the limit iff the state reached after tau under the present controller is in that kernel:
    60 - s*tau >= 59.4 + s*Tr   <=>   tau <= 0.6/s - Tr.
"""
import numpy as np
f0, S, dP, Tr, flim = 60.0, 50000.0, 1500.0, 2.0, 59.4

def nadir(H, tau, Tr=Tr, dt=1e-4, T=40.0):
    s = f0 * dP / (2 * H * S)
    f, pr, t, fmin, tcross = f0, 0.0, 0.0, f0, None
    while t < T:
        if t >= tau: pr += dt * (1.0 - pr) / Tr          # share of the lost power replaced
        f += dt * (-s * (1.0 - pr)); t += dt
        if f < fmin: fmin = f
        if tcross is None and f < flim: tcross = t
    return fmin, tcross

for H in (4.0, 2.0):
    s = f0 * dP / (2 * H * S)
    print("H = %.0f s: initial slope s = %.4f Hz/s ; time to 59.4 Hz with no response = %.3f s" % (H, s, (f0 - flim) / s))
    fm, tc = nadir(H, 0.0)
    print("   response from t=0 (Tr=2 s): nadir %.4f Hz (closed form %.4f) ; crosses 59.4 at %s" % (fm, f0 - s * Tr, "never" if tc is None else "%.3f s (closed form %.3f)" % (tc, -Tr * np.log(1 - (f0 - flim) / (s * Tr)))))
    edge = flim + s * Tr
    tmax = (f0 - flim) / s - Tr
    print("   kernel edge of the new goal: f >= %.3f Hz ; latest hand-over tau_d + tau_a = %.3f s%s" % (edge, tmax, "" if tmax >= 0 else "  -> negative: the state is outside the kernel at the instant of the loss"))
    for tau in (0.0, 0.3, 0.5, 0.6, 0.667, 0.7, 0.8, 1.0):
        fm, tc = nadir(H, tau)
        pred = (f0 - s * tau) >= edge - 1e-9
        print("     tau=%.3f s: simulated nadir %.4f Hz -> %s ; condition (15.7) says %s" % (tau, fm, "kept" if fm >= flim - 5e-4 else "LOST", "kept" if pred else "lost"))

print("\nRemedies sized (new goal keeps 59.4 Hz):  s*(tau + Tr) <= 0.6 Hz")
for H in (4.0, 2.0):
    s = f0 * dP / (2 * H * S)
    for tau in (0.2, 0.5, 1.0):
        print("  H=%.0f s, hand-over after %.1f s: reserve time constant must be at most %.2f s" % (H, tau, (f0 - flim) / s - tau))
    print("  H=%.0f s, Tr=2 s: largest loss that leaves 0.5 s for the hand-over: %.0f MW" % (H, 0.6 * 2 * H * S / (f0 * (0.5 + Tr))))

print("\nTiming remedies with the book's own worked problems")
print("  Chapter 7 worked problem: TB=45, tau_d=8, authorization 12, implementation 30 -> M = %d min ; authorization given in advance -> M = %d min" % (45 - 8 - 12 - 30, 45 - 8 - 30))
print("  Exercise 16.1: TB=15, tau_d=3, approvals 4+5, implementation 6 -> M = %d min ; approvals given in advance -> M = %d min" % (15 - 3 - 4 - 5 - 6, 15 - 3 - 6))
print("  Texas, Feb 15 2021: limit 9 min below 59.4 Hz, 4 min 23 s used -> margin %d min %d s" % divmod(9 * 60 - (4 * 60 + 23), 60))
