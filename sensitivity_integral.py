"""Candidate 2 (Bode's integral) and candidate 3 (internal model), applied to the policy rule (24.4) with a report d periods old:
   a(k+1) = a(k) + K e(k-d),  e = y* - y,  y = a + w   (w: a disturbance added to the outcome).
Error response to the disturbance: e = -S w with  S(z) = (z-1) z^d / (z^(d+1) - z^d + K).
(1) Discrete Bode integral (Sung and Hara 1988; Jensen's formula): (1/pi) * integral_0^pi ln|S(e^{j theta})| d theta = 0
    whenever the loop is stable. Check by quadrature.
(2) Where the rule attenuates (|S|<1) and where it amplifies (|S|>1): crossover period and peak amplification.
(3) Internal model: the rule holds a model of a constant (the factor z-1). A target rising by r per period leaves a
    standing gap r/K; a constant target leaves none. Check by simulation.
"""
import numpy as np
from scipy.integrate import quad

def S(theta, K, d):
    z = np.exp(1j * theta)
    return (z - 1) * z ** d / (z ** (d + 1) - z ** d + K)

print("(1),(2)  K, d : Bode integral (should be 0) ; crossover period (disturbances slower than this are reduced) ; peak amplification and its period")
for K, d in ((0.5, 0), (1.0, 0), (1.5, 0), (0.25, 1), (0.5, 1), (0.9, 1), (0.148, 2), (0.25, 2), (0.5, 2), (0.6, 2)):
    f = lambda t: np.log(np.abs(S(t, K, d)))
    th = np.linspace(1e-6, np.pi, 400001)
    mag = np.abs(S(th, K, d))
    ipk = mag.argmax()
    val = quad(f, 0, np.pi, limit=2000, points=[th[ipk]])[0] / np.pi
    below = mag < 1
    icross = np.argmax(~below)          # first frequency where |S| reaches 1
    print("  K=%.3f d=%d : integral %+.2e ; crossover period %.2f periods ; peak |S| = %.2f at period %.2f ; share of frequencies amplified %.2f" % (
        K, d, val, 2 * np.pi / th[icross], mag[ipk], 2 * np.pi / th[ipk], (~below).mean()))

print("\n(1') an unstable loop gains nothing: K=0.7, d=2 (beyond the limit 0.618): Jensen gives sum of ln|closed-loop poles outside the circle| subtracted")
c = [1, -1, 0, 0.7]; r = np.roots(c); print("   closed-loop poles", np.round(r, 4), " -> formula does not apply (loop unstable)")

print("\n(3) standing gap for a rising target, rule (24.4), report current (d=0) and one period old (d=1)")
for K, d, r in ((0.5, 0, 1.0), (0.5, 1, 1.0), (0.25, 2, 1.0), (1.0, 0, 1.0)):
    n = 400; a = np.zeros(n + 1); e = np.zeros(n + 1)
    for k in range(n):
        ystar = 10 + r * k
        e[k] = ystar - a[k]
        a[k + 1] = a[k] + K * (e[k - d] if k - d >= 0 else 0.0)
    print("  K=%.2f d=%d slope r=%.1f : gap after %d periods = %.4f ; r/K = %.4f ; constant target gap -> 0" % (K, d, r, n - 1, e[n - 1], r / K))
# a rule with a second sum (a model of a ramp) closes the gap:  a(k+1) = a(k) + K e(k) + s(k), s(k+1) = s(k) + Ki e(k)
K, Ki, r = 0.5, 0.1, 1.0; n = 400; a = 0.0; s = 0.0
for k in range(n):
    e = 10 + r * k - a; a, s = a + K * e + s, s + Ki * e
print("  with a second sum (K=0.5, Ki=0.1): gap after %d periods = %.2e" % (n - 1, e))
