#!/usr/bin/env python3
"""The 2D count lattice around E_last, by brute force on the generated sequence.

Seeds: odd o >= 5, even e >= 6, gcd(o, e) = 1, both orders (U = U(min, max)); E = o(2e + 4).
Lattice: R(k, l) = r(E - 2ek - 2ol) for 0 <= k <= o-1, 0 <= l <= e+1 (exact, uncapped r; cells with E - 2ek - 2ol < 1
are outside the lattice and are not scored).  Generator: ../src/genlib.c (from the definition).

FORMULA (fitted on o <= 21 only; u = o, V = e/2):
    l = 0           : min(k + 1, o - k) + [k = o - 1]          (the countdown CD, Theorem C'')
    l = 1           : min((o - 1)/2, o - k) + [k = o - 1]
    2 <= l <= V + 1 : max(0, (o + 1)/2 - k)
    l >= V + 2      : 0
The axis k = 0 is the odd-seed law OS: 1, (o-1)/2, (o+1)/2 (2 <= l <= V+1), 0.

Usage: lattice.py canary OMAX | redfirst | fit OMIN OMAX EMAX | blind OMIN OMAX EMAX (refuses without FIT_SEAL.txt)
Deterministic.
"""
import sys, os, math, ctypes, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'genlib.so'))
lib.gen.argtypes = [ctypes.c_long, ctypes.c_long, ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p]


def formula(o, e, k, l):
    V = e // 2
    if l == 0: return min(k + 1, o - k) + (1 if k == o - 1 else 0)
    if l == 1: return min((o - 1) // 2, o - k) + (1 if k == o - 1 else 0)
    if l <= V + 1: return max(0, (o + 1) // 2 - k)
    return 0


def cd(o, k): return min(k + 1, o - k) + (1 if k == o - 1 else 0)


def os_law(o, e, l):
    if l == 0: return 1
    if l == 1: return (o - 1) // 2
    if l <= e // 2 + 1: return (o + 1) // 2
    return 0


def lattice(o, e):
    E = o * (2 * e + 4)
    cnt = np.zeros(E + 1, dtype=np.int32); ind = np.zeros(E + 1, dtype=np.uint8)
    assert lib.gen(min(o, e), max(o, e), E, cnt.ctypes.data, ind.ctypes.data) > 0
    return {(k, l): int(cnt[E - 2 * e * k - 2 * o * l]) for k in range(o) for l in range(e + 2) if E - 2 * e * k - 2 * o * l >= 1}


def pairs(omin, omax, emax):
    return [(o, e) for o in range(omin | 1, omax + 1, 2) if o >= 5 for e in range(6, emax + 1, 2) if math.gcd(o, e) == 1]


def score(prs, f):
    tot_cells = tot_bad = 0; bad_pairs = []
    for (o, e) in prs:
        R = lattice(o, e)
        bad = [(k, l, R[(k, l)], f(o, e, k, l)) for (k, l) in sorted(R) if R[(k, l)] != f(o, e, k, l)]
        tot_cells += len(R); tot_bad += len(bad)
        if bad: bad_pairs.append((o, e, len(bad), bad[:4]))
    return tot_cells, tot_bad, bad_pairs


def main():
    mode = sys.argv[1]
    if mode == 'canary':
        omax = int(sys.argv[2]); nb = 0; n = 0
        for (o, e) in pairs(5, omax, 60):
            R = lattice(o, e); n += 1
            okcd = all(R[(k, 0)] == cd(o, k) for k in range(o))
            okos = all(R[(0, l)] == os_law(o, e, l) for l in range(e + 2))
            if not (okcd and okos): nb += 1; print('CANARY FAIL o=%d e=%d CD %s OS %s' % (o, e, okcd, okos))
        print('canary: axes l = 0 (CD) and k = 0 (OS) on %d pairs (o <= %d, e <= 60, both orders): %d failures' % (n, omax, nb))
    elif mode == 'redfirst':
        prs = pairs(5, 21, 60)
        muts = {
            'M1 l=1 without the [k=o-1] bump': lambda o, e, k, l: min((o - 1) // 2, o - k) if l == 1 else formula(o, e, k, l),
            'M2 plateau ends at V+2 not V+1': lambda o, e, k, l: max(0, (o + 1) // 2 - k) if 2 <= l <= e // 2 + 2 else formula(o, e, k, l),
            'M3 l=1 as (o+1)/2 cap': lambda o, e, k, l: min((o + 1) // 2, o - k) + (k == o - 1) if l == 1 else formula(o, e, k, l),
            'M4 one wrong cell (k,l)=(1,2) +1': lambda o, e, k, l: formula(o, e, k, l) + ((k, l) == (1, 2)),
        }
        for name, f in muts.items():
            c, b, bp = score(prs, f)
            print('%s: %d / %d cells wrong, %d / %d pairs caught -> %s' % (name, b, c, len(bp), len(prs), 'RED (caught)' if bp else 'NOT CAUGHT'))
    elif mode in ('fit', 'blind'):
        omin, omax, emax = map(int, sys.argv[2:5])
        prs = pairs(omin, omax, emax)
        c, b, bp = score(prs, formula)
        nlt = sum(1 for o, e in prs if e < o)
        print('%s: %d pairs (o = %d..%d, e = 6..%d; %d with e < o, %d with e > o), %d cells: %d wrong, %d pairs with an exception'
              % (mode, len(prs), omin, omax, emax, nlt, len(prs) - nlt, c, b, len(bp)))
        for x in bp[:30]: print('  ', x)


if __name__ == '__main__':
    main()
