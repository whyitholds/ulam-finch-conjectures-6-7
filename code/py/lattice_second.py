#!/usr/bin/env python3
"""The second, separately written check of the 2D count law R(k,l) = r(E - 2ek - 2ol), E = o(2e+4), V = e/2, for 0 <= k <= o-1,
0 <= l <= e+1, argument >= 1.  Terms of U(min(o,e), max(o,e)) from ugen (membership only); r(n) counted exactly
here as #{a < b terms, a + b = n}.  Same law as lattice.py, re-typed."""
import sys, subprocess, os, math
HERE = os.path.dirname(os.path.abspath(__file__))

def law(o, e, k, l, mut=None):
    V = e // 2
    if l == 0: return min(k + 1, o - k) + (k == o - 1)
    if l == 1: return min((o - 1) // 2, o - k) + (k == o - 1)
    if 2 <= l <= V + 1 + (1 if mut == 'plateau+1' else 0): return max(0, (o + 1) // 2 - k)
    return 0

def run(o, e, mut=None):
    a, b = min(o, e), max(o, e)
    E = o * (2 * e + 4)
    T = [int(x) for x in subprocess.run([os.path.join(HERE, '..', 'build', 'ugen_terms'), str(a), str(b), str(E)], capture_output=True, text=True, check=True).stdout.split()]
    S = set(T)
    bad = cells = 0; first = None
    for k in range(o):
        for l in range(e + 2):
            n = E - 2 * e * k - 2 * o * l
            if n < 1: continue
            r = sum(1 for x in T if 2 * x < n and (n - x) in S)
            cells += 1
            if r != law(o, e, k, l, mut):
                bad += 1
                if first is None: first = (k, l, r, law(o, e, k, l, mut))
    print('o=%d e=%d (%s-first) cells=%d wrong=%d%s%s' % (o, e, 'odd' if o < e else 'even', cells, bad,
          ' first=%s' % (first,) if first else '', (' mut=' + mut) if mut else ''), flush=True)

if __name__ == '__main__':
    pairs = [(5, 6), (5, 8), (5, 22), (7, 8), (7, 30), (9, 14), (11, 40), (13, 54),
             (7, 6), (17, 6), (11, 6), (11, 8), (19, 10), (13, 6), (31, 6), (13, 10), (15, 8), (25, 12), (21, 16), (41, 22)]
    for o, e in pairs:
        assert math.gcd(o, e) == 1
        run(o, e)
    run(13, 10, 'plateau+1'); run(7, 30, 'plateau+1')
