#!/usr/bin/env python3
"""Brute-force check of every clause of the Theorem C'' sketch, in BOTH orders of the seeds.

U = U(min(u, v), max(u, v)) from the definition (genlib.c via ctypes; exact uncapped r(n)); u odd >= 5, v even >= 6,
gcd(u, v) = 1.  Frame as in the appendix of the companion paper: n = u*i + j*v, 0 <= i < v (column i, row j) -- the SAME frame
in both orders (row = coefficient of the even seed v, column = coefficient of the odd seed u).
Clauses:
  STRIP  rows 0..u are the Kravitz-Steinerberger set (i = 1, or j = 1, or i, j both odd >= 3)
  ROWS   Lemma A.2': R_{u+1} = {0}, R_{u+2} = {v-1}, R_{u+3} = {1, v-1}, R_{u+2m} = {} (2 <= m <= (u-1)/2),
         R_{u+2m+1} = {1} (2 <= m <= (u-3)/2), R_{2u} = {1, 4, 5}
  COUNTS every count N(i, j) of the table of Lemma A.2' (N = r(n) minus the step pair u + (n - u))
  XC2    Lemma A.3'' (general): the even cells above row 2u below E_last are exactly (0, 2u+t) with t*v < 4u and
         (2, 2u+t) with t*v < 2u (t >= 1); none is a term; the NAMED pairs alone number at least 2:
           (0,2u+t) t odd : (i1, t) + (v-i1, u), i1 odd             -> exactly v/2
           (0,2u+t) t even: (1, j1) + (v-1, u+t-j1), j1 even in [t, u-1] -> exactly (u+1-t)/2
           (2,2u+t) t odd : (i1, t) + (v+2-i1, u), i1 odd in [3, v-1] -> exactly v/2 - 1
           (2,2u+t) t even: (1, j1) + (1, 2u+t-j1), j1 even in [t, u-1] -> exactly (u+1-t)/2
  ELT    (E<): the even terms below E_last = u(2v+4) are exactly v + 2uq, 0 <= q <= v/2, and E_last is a term
  CD     r(E_last - 2vk) = min(k+1, u-k) + [k = u-1], 0 <= k <= u-1                 (Theorem C's conclusion)
  OS     r(E_last - 2uk) = 1, (u-1)/2, (u+1)/2 for 2 <= k <= v/2+1, 0 for v/2+2 <= k <= v+1   (along the odd seed)
Usage: theorem_c2.py control | redfirst | sweep UMIN UMAX [lt|gt] VMAX | smallv VLIST UMAX | one U V
Deterministic.
"""
import sys, math, os, ctypes
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_lib = ctypes.CDLL(os.path.join(HERE, '..', 'build', 'genlib.so'))
_lib.gen.argtypes = [ctypes.c_long, ctypes.c_long, ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p]


def gen(u, v, L):
    a, b = min(u, v), max(u, v)
    cnt = np.zeros(L + 1, dtype=np.int32); ind = np.zeros(L + 1, dtype=np.uint8)
    T = _lib.gen(a, b, L, cnt.ctypes.data, ind.ctypes.data)
    assert T > 0
    return ind, cnt


def ks(i, j):
    return i == 1 or j == 1 or (i % 2 == 1 and j % 2 == 1 and i >= 3 and j >= 3)


def claim_rows(u, v):
    c = {u + 1: {0}, u + 2: {v - 1}, u + 3: {1, v - 1}, 2 * u: {1, 4, 5}}
    for m in range(2, (u - 1) // 2 + 1): c[u + 2 * m] = set()
    for m in range(2, (u - 3) // 2 + 1): c[u + 2 * m + 1] = {1}
    assert sorted(c) == list(range(u + 1, 2 * u + 1))
    return c


def cd_law(u, k):
    return min(k + 1, u - k) + (1 if k == u - 1 else 0)


def os_law(u, v, k):
    if k == 0: return 1
    if k == 1: return (u - 1) // 2
    if k <= v // 2 + 1: return (u + 1) // 2
    return 0


def check(u, v, rows=None, cdl=cd_law, osl=os_law, xc_two=2):
    assert u % 2 == 1 and v % 2 == 0 and math.gcd(u, v) == 1 and u >= 5 and v >= 6
    L = 3 * u * v + 1          # rows 0..2u complete, and E_last < 3uv since v > 4
    ind, cnt = gen(u, v, L)
    X = lambda i, j: (0 <= i < v and j >= 0 and int(ind[u * i + j * v])) if (u * i + j * v) <= L else None
    R = lambda j: {i for i in range(v) if ind[u * i + j * v]}
    out = {}
    bad = [(i, j) for j in range(u + 1) for i in range(v) if u * i + j * v > 0 and bool(ind[u * i + j * v]) != ks(i, j)]
    out['STRIP'] = (not bad, bad[:4])
    rows = rows or claim_rows(u, v)
    badr = {j: (sorted(R(j))[:8], sorted(s)[:8]) for j, s in rows.items() if R(j) != s}
    out['ROWS'] = (not badr, badr)
    # COUNTS (the table of Lemma A.2')
    def F(i, j):
        n = u * i + j * v
        return int(cnt[n]) - (int(ind[n - u]) if i >= 1 else 0)
    bc = []
    def want(c, tag):
        if not c: bc.append(tag)
    j = u + 1; want(F(0, j) == 1 and F(1, j) == 1 and all(F(i, j) >= 2 for i in range(2, v)), 'u+1')
    j = u + 2; want(all(F(i, j) == 1 + ((u - 1) // 2) * (i % 2 == 0 and i >= 2) + (v - 1 - i) // 2 for i in range(v)), 'u+2')
    j = u + 3
    want(F(0, j) == 2 and F(1, j) == 1 and F(2, j) >= 1 and F(v - 1, j) == 1, 'u+3 ends')
    want(all(F(i, j) == 0 for i in range(3, v - 2, 2)) and all(F(i, j) >= 2 for i in range(4, v - 1, 2)), 'u+3 mid')
    j = u + 4
    want(all(F(i, j) == (v - i) // 2 + (i >= 1) + (i == v - 1) + (i % 2) + ((u - 3) // 2) * (i % 2 == 0 and i >= 2)
             for i in range(v)), 'u+4')
    for m in range(3, (u - 1) // 2 + 1):
        j = u + 2 * m
        want(all(F(i, j) >= 2 for i in range(v)), 'odd row u+%d' % (2 * m))
        want(F(v - 1, j) >= 2 and F(v - 2, j) >= 3 and F(v - 3, j) >= 3, 'odd row u+%d top' % (2 * m))
    for m in range(2, (u - 3) // 2 + 1):
        j = u + 2 * m + 1
        want(F(0, j) == m + 1 and F(1, j) == 1 and F(2, j) >= m - 1 >= 1, 'even row u+%d bottom' % (2 * m + 1))
        want(all(F(i, j) == 0 for i in range(3, v, 2)) and all(F(i, j) >= 2 for i in range(4, v, 2)), 'even row u+%d' % (2 * m + 1))
    j = 2 * u
    w7 = [(u + 1) // 2, 1, (u - 3) // 2, 0, 1, 0, 1][:min(7, v)]
    want([F(i, j) for i in range(min(7, v))] == w7, 'row 2u bottom %s' % [F(i, j) for i in range(min(7, v))])
    want(all(F(i, j) == 0 for i in range(7, v, 2)) and all(F(i, j) >= 2 for i in range(8, v, 2)), 'row 2u rest')
    out['COUNTS'] = (not bc, bc)
    # XC2 (Lemma A.3'')
    E = u * (2 * v + 4)
    cells = {(i, jj) for jj in range(2 * u + 1, 2 * u + 1 + 4 * u // v + 2) for i in range(0, v, 2) if u * i + jj * v < E}
    claim = {(0, 2 * u + t) for t in range(1, 4 * u) if t * v < 4 * u} | {(2, 2 * u + t) for t in range(1, 4 * u) if t * v < xc_two * u}
    bx = []
    if cells != claim: bx.append(('list', sorted(cells - claim)[:4], sorted(claim - cells)[:4]))
    for (i, jj) in sorted(cells):
        t = jj - 2 * u; n = u * i + jj * v
        if ind[n]: bx.append(('term', i, jj))
        if i == 0 and t % 2 == 1:
            c = sum(1 for i1 in range(1, v, 2) if X(i1, t) and X(v - i1, u)); w = v // 2
        elif i == 0:
            c = sum(1 for j1 in range(t, u, 2) if X(1, j1) and X(v - 1, u + t - j1)); w = (u + 1 - t) // 2
        elif t % 2 == 1:
            c = sum(1 for i1 in range(3, v, 2) if X(i1, t) and X(v + 2 - i1, u)); w = v // 2 - 1
        else:
            c = sum(1 for j1 in range(t, u, 2) if X(1, j1) and X(1, 2 * u + t - j1)); w = (u + 1 - t) // 2
        if c != w or w < 2 or cnt[n] < c: bx.append(('named', i, jj, c, w, int(cnt[n])))
    out['XC2'] = (not bx, bx[:4])
    ev = {n for n in range(0, E, 2) if ind[n]}
    exp = {v + 2 * u * q for q in range(v // 2 + 1)}
    out['ELT'] = (ev == exp and ind[E] == 1, (sorted(ev - exp)[:4], sorted(exp - ev)[:4], int(ind[E])))
    got = [int(cnt[E - 2 * v * k]) for k in range(u)]
    out['CD'] = (got == [cdl(u, k) for k in range(u)], got)
    got2 = [int(cnt[E - 2 * u * k]) for k in range(v + 2)]
    out['OS'] = (got2 == [osl(u, v, k) for k in range(v + 2)], got2)
    return out


def fmt(u, v, out):
    s = ' '.join('%s=%s' % (k, 'ok' if ok else 'FAIL') for k, (ok, d) in out.items())
    fails = {k: d for k, (ok, d) in out.items() if not ok}
    return 'u=%d v=%d (%s) %s%s' % (u, v, 'v<u' if v < u else 'v>u', s, ('  ' + repr(fails)[:300]) if fails else '')


def sweep(pairs):
    tot = 0; nf = {}
    for (u, v) in pairs:
        out = check(u, v); tot += 1
        for k, (ok, d) in out.items():
            if not ok:
                nf[k] = nf.get(k, 0) + 1
        if not all(ok for ok, _ in out.values()): print(fmt(u, v, out))
    print('pairs %d; failures per clause %s' % (tot, nf or '{} (none)'))


def main():
    mode = sys.argv[1]
    if mode == 'control':
        # the companion paper's own cases first (v > u): u = 5 and odd u >= 7 must reproduce Lemma A.2 / A.2' and the countdown exactly
        for (u, v) in [(5, 22), (5, 46), (5, 98), (5, 304), (7, 30), (7, 44), (7, 290), (9, 38), (11, 46)]:
            rows = {6: {0}, 7: {v - 1}, 8: {1, v - 1}, 9: set(), 10: {1, 4, 5}} if u == 5 else None
            print(fmt(u, v, check(u, v, rows=rows)))
        # then the new order v < u, the smallest cases and three larger ones
        for (u, v) in [(7, 6), (11, 6), (11, 8), (13, 10), (17, 12), (29, 28), (59, 58), (101, 6), (101, 50)]:
            print(fmt(u, v, check(u, v)))
    elif mode == 'redfirst':
        # deliberately wrong claims; each must FAIL on its named clause
        print('M1 CD with [k = u-2]:', fmt(17, 12, check(17, 12, cdl=lambda u, k: min(k + 1, u - k) + (k == u - 2))))
        print('M2 CD = k+1 for all k:', fmt(17, 12, check(17, 12, cdl=lambda u, k: k + 1)))
        print('M3 OS (u+1)/2 at k=1:', fmt(17, 12, check(17, 12, osl=lambda u, v, k: (u + 1) // 2 if k == 1 else os_law(u, v, k))))
        r = claim_rows(17, 12); r[34] = {1, 4}
        print('M4 R_2u = {1,4}:', fmt(17, 12, check(17, 12, rows=r)))
        print('M5 XC2 (2,2u+t) to 4u/v:', fmt(29, 6, check(29, 6, xc_two=4)))
    elif mode == 'sweep':
        umin, umax, side, vmax = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
        pairs = []
        for u in range(umin | 1, umax + 1, 2):
            if u < 5: continue
            vs = range(6, u, 2) if side == 'lt' else range(u + 1 + (u % 2 == 0), vmax + 1, 2)
            for v in vs:
                if v % 2 == 0 and v >= 6 and math.gcd(u, v) == 1 and (side == 'lt' or v <= vmax): pairs.append((u, v))
        sweep(pairs)
    elif mode == 'smallv':
        vl = [int(x) for x in sys.argv[2].split(',')]; umax = int(sys.argv[3])
        sweep([(u, v) for v in vl for u in range(v + 1, umax + 1, 2) if u % 2 and math.gcd(u, v) == 1])
    elif mode == 'one':
        u, v = int(sys.argv[2]), int(sys.argv[3]); print(fmt(u, v, check(u, v)))


if __name__ == '__main__':
    main()
