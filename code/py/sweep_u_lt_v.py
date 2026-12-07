#!/usr/bin/env python3
"""Brute-force check of the general-u form of Lemma A.2 of the companion paper.

U(u, v) is generated from the definition (seeds u < v; n > v is a term iff it has exactly one representation as a
sum of two distinct earlier terms), with the exact count r(n) kept for every n < L. No project code is imported.
Coordinates: n = u*i + j*v with 0 <= i < v (column i, row j), as in the appendix of the companion paper.

Claims checked (for odd u >= 5, even v > u, gcd(u, v) = 1):
  STRIP   rows 0..u are the Kravitz-Steinerberger set: i = 1, or j = 1, or i, j both odd >= 3.
  ROWS    R_{u+1} = {0}, R_{u+2} = {v-1}, R_{u+3} = {1, v-1}, R_{u+2m} = {} (2 <= m <= (u-1)/2),
          R_{u+2m+1} = {1} (2 <= m <= (u-3)/2), R_{2u} = {1, 4, 5}.
  ELT     (E<): the even terms below E_last = u(2v+4) are exactly v + 2uq, 0 <= q <= v/2, and E_last is a term.
  CD      r(E_last - 2vk) = min(k+1, u-k) + [k = u-1] for 0 <= k <= u-1 (Theorem C's conclusion).
  XC      the extra even cells below E_last above row 2u (only for v < 4u): (0,2u+1), (2,2u+1), (0,2u+2), (0,2u+3)
          are not terms, and no other cell with row > 2u lies below E_last.
Usage: bf.py control | bf.py redfirst | bf.py u3 | bf.py general | bf.py sweep UMIN UMAX VMAX | bf.py one U V
"""
import sys, math, time
import numpy as np


def gen(u, v, L):
    """indicator ind[n] and exact r(n) for n < L, U(u, v) with u < v."""
    assert u < v
    ind = np.zeros(L, dtype=np.uint8)
    cnt = np.zeros(L, dtype=np.int32)
    terms = np.zeros(L, dtype=np.int64)
    k = 0
    for t in (u, v):
        if k:
            idx = t + terms[:k]
            idx = idx[idx < L]
            cnt[idx] += 1
        terms[k] = t; k += 1; ind[t] = 1
    for n in range(v + 1, L):
        if cnt[n] == 1:
            idx = n + terms[:k]
            idx = idx[idx < L]
            cnt[idx] += 1
            terms[k] = n; k += 1; ind[n] = 1
    return ind, cnt


def row(u, v, ind, j):
    return {i for i in range(v) if ind[u * i + j * v]}


def ks(i, j):
    return i == 1 or j == 1 or (i % 2 == 1 and j % 2 == 1 and i >= 3 and j >= 3)


def claim_general(u, v):
    c = {u + 1: {0}, u + 2: {v - 1}, u + 3: {1, v - 1}, 2 * u: {1, 4, 5}}
    for m in range(2, (u - 1) // 2 + 1):
        c[u + 2 * m] = set()
    for m in range(2, (u - 3) // 2 + 1):
        c[u + 2 * m + 1] = {1}
    assert sorted(c) == list(range(u + 1, 2 * u + 1)), (u, sorted(c))
    return c


def claim_A2_u5(v):
    """Lemma A.2 of the companion paper, verbatim (u = 5)."""
    return {6: {0}, 7: {v - 1}, 8: {1, v - 1}, 9: set(), 10: {1, 4, 5}}


def check(u, v, claim=None, verbose=False):
    """returns a dict of clause -> (ok, detail)."""
    assert u % 2 == 1 and v % 2 == 0 and math.gcd(u, v) == 1 and v > u
    L = 3 * u * v + 1  # rows 0..2u complete: max n in row 2u is u(v-1) + 2uv < 3uv
    ind, cnt = gen(u, v, L)
    out = {}
    # STRIP
    bad = [(i, j) for j in range(u + 1) for i in range(v) if bool(ind[u * i + j * v]) != ks(i, j) and u * i + j * v > 0]
    out['STRIP'] = (not bad, bad[:5])
    # ROWS
    if claim is None:
        claim = claim_general(u, v)
    badr = {}
    for j, s in claim.items():
        got = row(u, v, ind, j)
        if got != s:
            badr[j] = (sorted(got)[:8], sorted(s)[:8])
    out['ROWS'] = (not badr, badr)
    # ELT
    E = u * (2 * v + 4)
    ev = {n for n in range(0, E, 2) if ind[n]}
    exp = {v + 2 * u * q for q in range(v // 2 + 1)}
    out['ELT'] = (ev == exp and ind[E] == 1, (sorted(ev - exp)[:5], sorted(exp - ev)[:5], int(ind[E])))
    # CD
    got = [int(cnt[E - 2 * v * k]) for k in range(u)]
    want = [min(k + 1, u - k) + (1 if k == u - 1 else 0) for k in range(u)]
    out['CD'] = (got == want, got if got != want else '')
    # XC: cells above row 2u that lie below E_last
    cells = [(i, j) for j in range(2 * u + 1, 2 * u + 5) for i in range(v) if u * i + j * v < E]
    even_cells = [(i, j) for (i, j) in cells if i % 2 == 0]
    xs = {(0, 2 * u + 1): v < 4 * u, (2, 2 * u + 1): v < 2 * u, (0, 2 * u + 2): v < 2 * u, (0, 2 * u + 3): 3 * v < 4 * u}
    expect_cells = {c for c, cond in xs.items() if cond}
    member = [c for c in even_cells if ind[u * c[0] + c[1] * v]]
    out['XC'] = (set(even_cells) == expect_cells and not member, (sorted(even_cells), member))
    return out


def fmt(u, v, out):
    s = ' '.join('%s=%s' % (k, 'ok' if ok else 'FAIL') for k, (ok, d) in out.items())
    fails = {k: d for k, (ok, d) in out.items() if not ok}
    return 'u=%d v=%d %s%s' % (u, v, s, ('  ' + repr(fails)) if fails else '')


def main():
    mode = sys.argv[1]
    if mode == 'control':
        # u = 5, three v >= 22: Lemma A.2's own statement, verbatim
        for v in (22, 46, 98, 304):
            out = check(5, v, claim=claim_A2_u5(v))
            L = 3 * 5 * v + 1
            ind, _ = gen(5, v, L)
            nums = sorted(5 * i + j * v for j in range(6, 11) for i in range(v) if ind[5 * i + j * v])
            paper = sorted([6 * v, 12 * v - 5, 8 * v + 5, 13 * v - 5, 10 * v + 5, 10 * v + 20, 10 * v + 25])
            print(fmt(5, v, out), ' numbers-in-rows-6..10 == paper list:', nums == paper)
    elif mode == 'redfirst':
        v = 22
        for name, mut in [('R10={1,4}', {10: {1, 4}}), ('R9={v-1}', {9: {v - 1}}), ('R8={1}', {8: {1}})]:
            c = claim_A2_u5(v); c.update(mut)
            out = check(5, v, claim=c)
            print('MUTANT %-10s' % name, fmt(5, v, out))
        # a mutant of the general claim at u = 7: R_{u+5} = {} instead of {1}
        c = claim_general(7, 30); c[12] = set()
        print('MUTANT general u=7 R12={}', fmt(7, 30, check(7, 30, claim=c)))
    elif mode == 'general':
        for u, vs in [(7, (30, 44, 290)), (9, (38, 56, 298)), (11, (46, 64, 296))]:
            for v in vs:
                t = time.time()
                out = check(u, v)
                print(fmt(u, v, out), ' (%.1fs)' % (time.time() - t))
    elif mode == 'sweep':
        umin, umax, vmax = map(int, sys.argv[2:5])
        nfail = 0; npairs = 0
        for u in range(umin, umax + 1, 2):
            t = time.time(); fu = 0; nu = 0
            for v in range(u + 1, vmax + 1):
                if v % 2 or math.gcd(u, v) != 1:
                    continue
                out = check(u, v)
                nu += 1
                if not all(ok for ok, _ in out.values()):
                    fu += 1
                    print(fmt(u, v, out))
            print('u=%d: %d pairs, %d failing, v in (%d, %d], %.0fs' % (u, nu, fu, u, vmax, time.time() - t), flush=True)
            nfail += fu; npairs += nu
        print('TOTAL %d pairs, %d failing' % (npairs, nfail))
    elif mode == 'u3':
        # natural negative control: (E<) fails at u = 3 (v = 8, 40, 44)
        for v in (8, 40, 44):
            u = 3; E = u * (2 * v + 4); ind, _ = gen(u, v, E + 1)
            ev = {n for n in range(0, E, 2) if ind[n]}; exp = {v + 2 * u * q for q in range(v // 2 + 1)}
            print('u=3 v=%d (E<) holds: %s extra %s' % (v, ev == exp, sorted(ev - exp)[:4]))
    elif mode == 'one':
        u, v = int(sys.argv[2]), int(sys.argv[3])
        print(fmt(u, v, check(u, v)))


if __name__ == '__main__':
    main()
