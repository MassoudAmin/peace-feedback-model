"""Where the teaching values of the three-person example came from: a scan of 1,080 sets of round numbers.

    python scan.py        about 20 minutes on one processor core, less on several

For each set it computes the largest Lyapunov exponent over 1,500 units of time (step 0.005) and lists the sets
whose exponent is above 0.15. The book uses one of them, (a, b, c, d, e, g) = (-1, 6, -8, 0, 6, -0.5).
Nothing in the book depends on this scan. It is here so that a reader can see the choice and make another."""
import itertools, multiprocessing, os
import model

A = (-1.0, -0.5); B = (4.0, 5.0, 6.0); C = (-8.0, -7.0, -6.0, -5.0, -4.0); D = (-0.2, 0.0, 0.2); E = (3.0, 4.0, 5.0, 6.0); G = (-0.5, -0.3, -0.2)

def one(p): return p, model.exponent(tend=1500.0, h=0.005, p=p)

if __name__ == '__main__':
    sets = list(itertools.product(A, B, C, D, E, G))
    with multiprocessing.Pool(os.cpu_count() or 1) as pool: res = pool.map(one, sets, chunksize=8)
    high = sorted((r for r in res if r[1] > 0.15), key=lambda r: -r[1])
    print('sets scanned: %d' % len(res))
    print('sets with an exponent above 0.15: %d' % len(high))
    print('sets with a negative exponent (the three settle): %d' % sum(r[1] < 0 for r in res))
    print()
    print('the twenty largest, as a  b  c  d  e  g  exponent')
    for p, le in high[:20]: print('%5.1f %4.0f %4.0f %5.1f %4.0f %5.1f   %.2f' % (*p, le))
    print()
    book = [r for r in res if r[0] == model.THREE][0]
    print('the set used in the book: exponent %.2f, place %d of %d' % (book[1], 1 + [r[0] for r in high].index(book[0]), len(high)))
