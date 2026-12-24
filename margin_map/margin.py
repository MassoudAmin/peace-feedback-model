"""The margin map of Chapter 21 of The Coupled World.

A margin is the distance from where a system is now to one of its limits ("a wall").
For each wall the map needs four numbers, in the wall's own units:
    m    the margin now
    f    the average rate at which the margin is being lost (negative if it is growing)
    s    the size of the random movement: the standard deviation of the change over one unit of time
    tau  the time a correction needs to take effect: the time to see plus the time to act
Everything else follows from equation (21.19) of the book.
"""
import math

LEVELS = [  # number, name, color, chance of being too late (upper limit), what to do
    (1, 'Clear',    '#2e7d32', 0.01, 'Keep watching.'),
    (2, 'Watch',    '#1565c0', 0.10, 'Check the reading and check that the remedy is ready.'),
    (3, 'Act',      '#f9a825', 0.50, 'Start the correction now.'),
    (4, 'Late',     '#ef6c00', 0.90, 'Start it, and prepare a faster remedy.'),
    (5, 'Too late', '#c62828', 1.00, 'This remedy is very unlikely to take effect in time. Use a faster one or limit the damage.'),
]

def _Phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2.0))

def _log_Phi(z):
    """log of the normal distribution function, accurate far into the lower tail."""
    if z > -8:
        return math.log(_Phi(z))
    return -0.5 * z * z - math.log(-z) - 0.5 * math.log(2 * math.pi) - 1 / (z * z)

def coordinates(m, f, s, tau):
    """Where a wall sits on the map: (distance, approach), both in units of s*sqrt(tau)."""
    u = s * math.sqrt(tau)
    return m / u, f * tau / u

def chance_xy(x, y):
    """Chance that the wall is reached before the correction takes effect, equation (21.19) in map coordinates."""
    if x <= 0:
        return 1.0
    return min(1.0, _Phi(y - x) + math.exp(min(0.0, 2 * x * y + _log_Phi(-x - y))))

def chance_too_late(m, f, s, tau):
    """Chance that a margin m, lost at the average rate f with noise s, is gone within the time tau."""
    if m <= 0:
        return 1.0
    if s <= 0:
        return 1.0 if f * tau >= m else 0.0
    return chance_xy(*coordinates(m, f, s, tau))

def level(p):
    """The level, 1 to 5, for a chance p of being too late."""
    for n, name, color, top, todo in LEVELS:
        if p < top:
            return n
    return 5

def time_left(m, f):
    """The computed time of equation (21.3): margin divided by its average rate of loss. Infinite if the margin is not shrinking."""
    return m / f if f > 0 else math.inf

def walls(A, b, x, v):
    """Distance to each wall of the region {z: A z <= b} from the point x, and the speed of approach when moving with velocity v.
    Returns a list of (distance, speed). Time to wall i at steady speed is distance/speed when the speed is positive."""
    out = []
    for a, bi in zip(A, b):
        n = math.sqrt(sum(c * c for c in a))
        out.append(((bi - sum(c * xi for c, xi in zip(a, x))) / n, sum(c * vi for c, vi in zip(a, v)) / n))
    return out

def start_by(m, f, tau):
    """The decision point: time left at the present rate less the time the remedy needs.
    Positive: the remedy can still be started that much later. Negative: that moment has passed."""
    return time_left(m, f) - tau
