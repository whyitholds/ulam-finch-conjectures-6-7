#!/usr/bin/env python3
"""Second, separately written check of Lemma A.2', Lemma A.3, Theorem C'.
Independent of sweep_u_lt_v.py: the sequence comes from ugen_bin.c (direct recount
of r(n) from the definition); coordinates, claims and counts are re-derived here from the statements.
Deterministic (no randomness).  usage: second_a.py main | ext [UMAX] | big | u3 | mutants
"""
import sys, os, math, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UGEN = os.path.join(HERE, '..', 'build', 'ugen_bin')


def gen(u, v, L):
    with tempfile.NamedTemporaryFile(dir=os.path.join(HERE, '..', 'build'), suffix='.bin', delete=False) as tf:
        path = tf.name
    try:
        subprocess.run([UGEN, str(u), str(v), str(L), path], check=True)
        raw = open(path, 'rb').read()
    finally:
        os.unlink(path)
    ind = np.frombuffer(raw[:L], dtype=np.uint8)
    r = np.frombuffer(raw[L:], dtype=np.int32)
    assert len(r) == L
    return ind, r


def ks(i, j):  # Kravitz-Steinerberger set, (column i, row j)
    return i == 1 or j == 1 or (i % 2 == 1 and j % 2 == 1 and i >= 3 and j >= 3)


def claim_rows(u, v):
    """Lemma A.2' as stated."""
    c = {u + 1: {0}, u + 2: {v - 1}, u + 3: {1, v - 1}, 2 * u: {1, 4, 5}}
    for m in range(2, (u - 1) // 2 + 1):
        c[u + 2 * m] = set()
    for m in range(2, (u - 3) // 2 + 1):
        c[u + 2 * m + 1] = {1}
    return c


def check(u, v, rows_claim=None):
    assert u % 2 == 1 and v % 2 == 0 and v > u and math.gcd(u, v) == 1
    E = u * (2 * v + 4)
    L = 3 * u * v + 1
    ind, r = gen(u, v, L)
    uinv = pow(u, -1, v)

    def cell(n):
        i = (n * uinv) % v
        j, rem = divmod(n - u * i, v)
        assert rem == 0
        return i, j

    def num(i, j):
        return u * i + j * v

    def chi(i, j):
        if i < 0:
            return 0
        return int(ind[num(i, j)])

    def N(i, j):
        return int(r[num(i, j)]) - chi(i - 1, j)

    fails = []
    # 1. strip
    for j in range(u + 1):
        for i in range(v):
            n = num(i, j)
            if n > 0 and bool(ind[n]) != ks(i, j):
                fails.append(('STRIP', i, j)); break
    # 2. rows u+1..2u exactly as A.2'
    claim = rows_claim if rows_claim is not None else claim_rows(u, v)
    assert sorted(claim) == list(range(u + 1, 2 * u + 1))
    for j in range(u + 1, 2 * u + 1):
        got = {i for i in range(v) if ind[num(i, j)]}
        if got != claim[j]:
            fails.append(('ROW', j, sorted(got)[:6], sorted(claim[j])[:6]))
    # 3. (E<) and E_last in U
    ev = {n for n in range(2, E, 2) if ind[n]}
    want = {v + 2 * u * q for q in range(v // 2 + 1)}
    if ev != want:
        fails.append(('E<', sorted(ev - want)[:4], sorted(want - ev)[:4]))
    if not ind[E]:
        fails.append(('ELAST_NOT_TERM',))
    # 4. countdown (Theorem C's conclusion)
    cd = [int(r[E - 2 * v * k]) for k in range(u)]
    cdw = [min(k + 1, u - k) + (k == u - 1) for k in range(u)]
    if cd != cdw:
        fails.append(('COUNTDOWN', cd, cdw))
    # 5. earlier even terms isolated
    for q in range(1, v // 2 + 1):
        e = v + 2 * u * q
        if r[e] != 1:
            fails.append(('EARLIER_r', q, int(r[e]))); break
        k = 1
        while e - 2 * v * k > 0:
            if r[e - 2 * v * k] != 0:
                fails.append(('EARLIER_k', q, k)); break
            k += 1
    # 6. Lemma A.3: the even cells above row 2u below E_last, and their type-B counts
    cells = set()
    for j in range(2 * u + 1, E // v + 2):
        for i in range(0, v, 2):
            if num(i, j) < E:
                cells.add((i, j))
    listed = {(0, 2 * u + 1): v < 4 * u, (2, 2 * u + 1): v < 2 * u,
              (0, 2 * u + 2): v < 2 * u, (0, 2 * u + 3): 3 * v < 4 * u}
    exp_cells = {c for c, ok in listed.items() if ok}
    if cells != exp_cells:
        fails.append(('A3_LIST', sorted(cells), sorted(exp_cells)))
    a3 = {}
    terms = np.flatnonzero(ind)
    tset = ind
    for (i, j) in sorted(cells):
        n = num(i, j)
        cls = {}
        for x in terms:
            if 2 * x >= n:
                break
            y = n - x
            if tset[y]:
                (i1, j1), (i2, j2) = cell(int(x)), cell(int(y))
                if j1 + j2 == j - u:
                    assert i1 + i2 == i + v
                    key = (min(j1, j2), max(j1, j2))
                    cls[key] = cls.get(key, 0) + 1
                else:
                    assert (i1 + i2, j1 + j2) == (i, j)
        nb = sum(cls.values())
        a3[(i, j)] = (nb, int(r[n]))
        # the classes named in the statements
        if (i, j) == (0, 2 * u + 1):
            ok = cls.get((1, u), 0) == v // 2
        elif (i, j) == (2, 2 * u + 1):
            ok = cls.get((1, u), 0) == v // 2 - 1
        elif (i, j) == (0, 2 * u + 2):
            evodd = sum(c for (a, b), c in cls.items() if a >= 2 and b <= u and (a % 2 == 0) != (b % 2 == 0))
            ok = cls.get((0, u + 2), 0) == 1 and evodd == (u - 1) // 2 and nb == (u + 1) // 2
        else:
            ok = cls.get((0, u + 3), 0) == 1 and cls.get((1, u + 2), 0) == 1 and cls.get((3, u), 0) == v // 2
        if not ok:
            fails.append(('A3_CLASS', (i, j), cls))
        if nb < 2 or ind[n]:
            fails.append(('A3_TERM', (i, j), nb))
    # 7. the counts N(i, j) of the statements' table
    j = u + 1
    if not (N(0, j) == 1 and N(1, j) == 1 and all(N(i, j) >= 2 for i in range(2, v))):
        fails.append(('N', j))
    j = u + 2
    if any(N(i, j) != 1 + ((u - 1) // 2) * (i % 2 == 0 and i >= 2) + (v - 1 - i) // 2 for i in range(v)):
        fails.append(('N', j))
    j = u + 3
    ok = N(0, j) == 2 and N(1, j) == 1 and N(2, j) >= 1 and N(v - 1, j) == 1
    ok &= all(N(i, j) == 0 for i in range(3, v - 2, 2)) and all(N(i, j) >= 2 for i in range(4, v - 1, 2))
    if not ok:
        fails.append(('N', j))
    j = u + 4
    if any(N(i, j) != (v - i) // 2 + (i >= 1) + (i == v - 1) + (i % 2) + ((u - 3) // 2) * (i % 2 == 0 and i >= 2)
           for i in range(v)):
        fails.append(('N', j))
    for m in range(3, (u - 1) // 2 + 1):  # odd rows u+2m
        j = u + 2 * m
        ok = all(N(i, j) >= 2 for i in range(v)) and N(v - 3, j) >= 3 and N(v - 2, j) >= 3 and N(v - 1, j) >= 2
        if not ok:
            fails.append(('N', j))
    for m in range(2, (u - 3) // 2 + 1):  # even rows u+2m+1
        j = u + 2 * m + 1
        # my own exact value of N(2, j): (u-2m-1)/2 strip pairs + (m-1) fold-back pairs
        ok = N(0, j) == m + 1 and N(1, j) == 1 and N(2, j) == (u - 2 * m - 1) // 2 + (m - 1) and m - 1 >= 1
        ok &= all(N(i, j) == 0 for i in range(3, v, 2)) and all(N(i, j) >= 2 for i in range(4, v, 2))
        if not ok:
            fails.append(('N', j, [N(i, j) for i in range(6)]))
    j = 2 * u
    w = [(u + 1) // 2, 1, (u - 3) // 2, 0, 1, 0, 1][:v]
    ok = [N(i, j) for i in range(min(7, v))] == w
    ok &= all(N(i, j) == 0 for i in range(7, v, 2)) and all(N(i, j) >= 2 for i in range(8, v, 2))
    if not ok:
        fails.append(('N', j, [N(i, j) for i in range(min(7, v))]))
    return fails, a3


def main():
    mode = sys.argv[1]
    if mode == 'main':
        tot = nf = 0
        per = []
        for u in range(5, 42, 2):
            cnt = fu = 0
            for v in range(u + 1, 6 * u + 1):
                if v % 2 or math.gcd(u, v) != 1:
                    continue
                f, a3 = check(u, v)
                cnt += 1
                if f:
                    fu += 1
                    print('FAIL u=%d v=%d %s' % (u, v, f[:3]))
            per.append('%d:%d' % (u, cnt))
            tot += cnt; nf += fu
            print('u=%d pairs=%d failing=%d' % (u, cnt, fu), flush=True)
        print('MAIN TOTAL pairs=%d failing=%d' % (tot, nf))
    elif mode == 'ext':
        # u = 5..41, even v coprime to u with 6u < v <= 600 (added mode: the original command for this range was not stored)
        tot = nf = 0
        umax = int(sys.argv[2]) if len(sys.argv) > 2 else 41
        for u in range(5, umax + 1, 2):
            for v in range(6 * u + 1, 601):
                if v % 2 or math.gcd(u, v) != 1:
                    continue
                f, a3 = check(u, v)
                tot += 1
                if f:
                    nf += 1; print('FAIL u=%d v=%d %s' % (u, v, f[:3]))
        print('EXT u=5..%d, v in (6u,600]: pairs=%d failing=%d' % (umax, tot, nf))
    elif mode == 'big':
        tot = nf = 0
        for u, vs in [(5, (1002, 2004)), (7, (1000, 1006)), (9, (1000, 1004)), (25, (1002, 1004)),
                      (41, (1000, 1002)), (43, (88, 300)), (61, (62, 400)), (99, (100, 302))]:
            for v in vs:
                f, a3 = check(u, v)
                tot += 1; nf += bool(f)
                print('u=%d v=%d %s A3=%s' % (u, v, 'ok' if not f else 'FAIL %s' % f[:3], a3), flush=True)
        print('BIG TOTAL pairs=%d failing=%d' % (tot, nf))
    elif mode == 'small':
        # the small-v corner at u = 5 (Cor 9.5's computer range) and v just above u, with the A.3 counts shown
        for u, v in [(5, 6), (5, 8), (5, 12), (5, 14), (5, 16), (5, 18), (7, 8), (7, 10), (9, 10), (41, 42), (41, 44)]:
            f, a3 = check(u, v)
            print('u=%d v=%d E_last=%d %s A3 cells (typeB, r)=%s' % (u, v, u * (2 * v + 4), 'ok' if not f else f, a3))
    elif mode == 'u3':
        bad = 0; n = 0
        for v in range(4, 301, 2):
            if math.gcd(3, v) != 1:
                continue
            E = 3 * (2 * v + 4); ind, r = gen(3, v, E + 1)
            ev = {x for x in range(2, E, 2) if ind[x]}; want = {v + 6 * q for q in range(v // 2 + 1)}
            n += 1
            holds = ev == want
            if holds or not ind[4 * v + 6]:
                bad += 1; print('u=3 v=%d (E<) holds=%s 4v+6 in U=%s' % (v, holds, bool(ind[4 * v + 6])))
        print('u=3: %d admissible v in (3,300]; (E<) holds or 4v+6 not a term in %d' % (n, bad))
    elif mode == 'mutants':
        u, v = 7, 30
        c = claim_rows(u, v); c[2 * u] = {1, 4}
        print('mutant R_2u={1,4}:', check(u, v, c)[0][:2])
        c = claim_rows(u, v); c[u + 5] = set()
        print('mutant R_u+5={}:', check(u, v, c)[0][:2])
        c = claim_rows(u, v); c[u + 3] = {1}
        print('mutant R_u+3={1}:', check(u, v, c)[0][:2])


if __name__ == '__main__':
    main()
