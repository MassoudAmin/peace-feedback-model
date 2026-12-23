"""The models behind the Romeo and Juliet worked examples of The Coupled World (Chapters 7, 8, and 17; project D.16).

Two people and a delay (Chapter 8):
    dR/dt = -aR R(t) + bR J(t - T)        R: Romeo's feeling for Juliet
    dJ/dt = -aJ J(t) + bJ R(t - T)        J: Juliet's feeling for Romeo
on the scale -1 (hate), 0 (indifference), +1 (love). aR and aJ are the rates at which a feeling fades when left
alone, bR and bJ the gains with which each responds to the other, and T the time by which each sees the other late.

A third person, Julio (Chapter 8):
    dJR/dt = a JR + b (R - L)     JR: Juliet's feeling for Romeo      R: Romeo's feeling for Juliet
    dR/dt  = c JR + d R
    dJL/dt = a JL + b (L - R)     JL: Juliet's feeling for Julio      L: Julio's feeling for Juliet
    dL/dt  = e JL + g L
with every feeling held between -1 and +1. It is a linear love triangle of the kind studied by Sprott (2004).

The three-person runs use plain Python arithmetic, one operation at a time, so every machine follows the same path."""
import cmath, math

# ------------------------------------------------------------------ two people and a delay
def pair(aR, aJ, bR, bJ, T, tend, h=0.002, R0=0.8, J0=0.0, limit=1.0):
    """Fourth-order Runge-Kutta with a fixed step h. Before time zero R = R0 and J = J0.
    Each feeling is held between -limit and +limit; limit=None takes the ends of the scale away. Returns t, R, J."""
    n = int(round(tend / h)); d = T / h; R = [0.0] * (n + 1); J = [0.0] * (n + 1); R[0] = R0; J[0] = J0
    def past(X, k, x0):                       # the value a time T ago, between two stored points if need be
        if k <= 0: return x0
        i = int(math.floor(k)); fr = k - i
        return X[i] if fr == 0 else X[i] * (1 - fr) + X[i + 1] * fr
    for k in range(n):
        if T == 0:
            f = lambda r, j, kk: (-aR * r + bR * j, -aJ * j + bJ * r)
        else:
            f = lambda r, j, kk: (-aR * r + bR * past(J, kk - d, J0), -aJ * j + bJ * past(R, kk - d, R0))
        k1 = f(R[k], J[k], k); k2 = f(R[k] + h / 2 * k1[0], J[k] + h / 2 * k1[1], k + .5)
        k3 = f(R[k] + h / 2 * k2[0], J[k] + h / 2 * k2[1], k + .5); k4 = f(R[k] + h * k3[0], J[k] + h * k3[1], k + 1)
        r = R[k] + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]); j = J[k] + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        if limit is not None: r = min(limit, max(-limit, r)); j = min(limit, max(-limit, j))
        R[k + 1] = r; J[k + 1] = j
    return [i * h for i in range(n + 1)], R, J

def swing_rate(aR, aJ, b2):
    """Rate of the swing at the limit, in radians per unit of time: (w^2 + aR^2)(w^2 + aJ^2) = b2^2, with b2 = |bR bJ|."""
    s = aR ** 2 + aJ ** 2
    return math.sqrt((-s + math.sqrt(s ** 2 - 4 * (aR ** 2 * aJ ** 2 - b2 ** 2))) / 2)

def limit_delay(aR, aJ, b2):
    """Longest delay at which a pair with gains of opposite sign settles; b2 = |bR bJ|. None if it settles at every delay."""
    if b2 <= aR * aJ: return None
    w = swing_rate(aR, aJ, b2)
    return (math.pi - math.atan(w / aR) - math.atan(w / aJ)) / (2 * w)

def root_real_part(aR, aJ, b2, T):
    """Real part of the root of (s + aR)(s + aJ) + b2 exp(-2 s T) = 0 nearest the swing at the limit (Newton's method).
    Negative: the swing dies out. Positive: it grows."""
    s = 1j * swing_rate(aR, aJ, b2)
    for _ in range(200):
        F = (s + aR) * (s + aJ) + b2 * cmath.exp(-2 * s * T); s = s - F / ((2 * s + aR + aJ) - 2 * T * b2 * cmath.exp(-2 * s * T))
    return s.real

def growth_rate(aR, aJ, bR, bJ, T):
    """Rate at which the size of (R, J) grows (+) or shrinks (-) between time 30 and time 60, with the ends of the scale taken away."""
    t, R, J = pair(aR, aJ, bR, bJ, T, 60.0, h=0.005, R0=1.0, limit=None); i = len(t) // 2
    A = lambda k: math.log(math.hypot(R[k], J[k]) + 1e-300)
    return (A(-1) - A(i)) / (t[-1] - t[i])

# ------------------------------------------------------------------ a third person
THREE = (-1.0, 6.0, -8.0, 0.0, 6.0, -0.5)      # a, b, c, d, e, g: the teaching values of Chapter 8
START = (0.5, 0.1, -0.2, 0.3)                  # JR, R, JL, L at time zero

def _step(x, h, p, limit):
    a, b, c, d, e, g = p; x0, x1, x2, x3 = x
    def f(u0, u1, u2, u3): return (a * u0 + b * (u1 - u3), c * u0 + d * u1, a * u2 + b * (u3 - u1), e * u2 + g * u3)
    k1 = f(x0, x1, x2, x3); h2 = h / 2
    k2 = f(x0 + h2 * k1[0], x1 + h2 * k1[1], x2 + h2 * k1[2], x3 + h2 * k1[3])
    k3 = f(x0 + h2 * k2[0], x1 + h2 * k2[1], x2 + h2 * k2[2], x3 + h2 * k2[3])
    k4 = f(x0 + h * k3[0], x1 + h * k3[1], x2 + h * k3[2], x3 + h * k3[3]); h6 = h / 6
    y = [x0 + h6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]), x1 + h6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
         x2 + h6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]), x3 + h6 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])]
    if limit is not None: y = [limit if v > limit else -limit if v < -limit else v for v in y]
    return y

def three(x0=START, tend=40.0, h=0.001, p=THREE, limit=1.0):
    """Returns t and the list of states (JR, R, JL, L). limit=None takes the ends of the scale away."""
    n = int(round(tend / h)); x = list(x0); X = [tuple(x)]
    for k in range(n): x = _step(x, h, p, limit); X.append(tuple(x))
    return [i * h for i in range(n + 1)], X

def exponent(x0=START, tend=4000.0, h=0.002, p=THREE, d0=1e-8):
    """Largest Lyapunov exponent: the average rate at which two runs that begin close together move apart.
    Two runs begin d0 apart in Romeo's feeling. After every step the gap is measured and the second run is brought
    back to d0 from the first, along the line between them. The first fifth of the run is left out."""
    x = list(x0); y = list(x0); y[1] += d0; n = int(tend / h); s = 0.0; m = 0; skip = n // 5
    for k in range(n):
        x = _step(x, h, p, 1.0); y = _step(y, h, p, 1.0)
        dd = math.sqrt((y[0] - x[0]) ** 2 + (y[1] - x[1]) ** 2 + (y[2] - x[2]) ** 2 + (y[3] - x[3]) ** 2)
        if dd < 1e-300: y = list(x); y[1] += d0; continue
        if k >= skip: s += math.log(dd / d0); m += 1
        q = d0 / dd; y = [x[i] + (y[i] - x[i]) * q for i in range(4)]
    return s / (m * h)

def time_apart(error, level=0.1, x0=START, tend=45.0, h=0.001, p=THREE):
    """Time at which two runs that begin `error` apart in Romeo's feeling are first more than `level` apart."""
    x = list(x0); y = list(x0); y[1] += error
    for k in range(int(round(tend / h)) + 1):
        if math.sqrt(sum((y[i] - x[i]) ** 2 for i in range(4))) > level: return k * h
        x = _step(x, h, p, 1.0); y = _step(y, h, p, 1.0)
    return None
