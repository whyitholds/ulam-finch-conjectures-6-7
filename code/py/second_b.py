#!/usr/bin/env python3
"""Second, separately written check of Theorem C'' in EITHER order of the seeds.
Independent of sweep_first.py: the sequence is U(min, max) from ugen_bin.c (direct
recount of r(n) from the definition); every claim is re-written here from the statements.
Frame: u = odd seed, v = even seed, n = u*i + j*v, 0 <= i < v (the same in both orders).
Deterministic.  usage: check2.py lt UMIN UMAX | smallv VLIST UMAX | gt UMIN UMAX | mutants | show U V
"""
import sys, os, math, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UGEN = os.path.join(HERE, '..', 'build', 'ugen_bin')


def gen(a, b, L):
    a, b = min(a, b), max(a, b)
    with tempfile.NamedTemporaryFile(dir=os.path.join(HERE, '..', 'build'), suffix='.bin', delete=False) as tf:
        path = tf.name
    try:
        subprocess.run([UGEN, str(a), str(b), str(L), path], check=True)
        raw = open(path, 'rb').read()
    finally:
        os.unlink(path)
    return np.frombuffer(raw[:L], dtype=np.uint8), np.frombuffer(raw[L:], dtype=np.int32)


def ks(i, j):
    return i == 1 or j == 1 or (i % 2 == 1 and j % 2 == 1 and i >= 3 and j >= 3)


def claim_rows(u, v):
    c = {u + 1: {0}, u + 2: {v - 1}, u + 3: {1, v - 1}, 2 * u: {1, 4, 5}}
    for m in range(2, (u - 1) // 2 + 1):
        c[u + 2 * m] = set()
    for m in range(2, (u - 3) // 2 + 1):
        c[u + 2 * m + 1] = {1}
    return c


def os_law(u, v, k):
    if k == 0:
        return 1
    if k == 1:
        return (u - 1) // 2
    if k <= v // 2 + 1:
        return (u + 1) // 2
    return 0


def check(u, v, rows_claim=None, a3_two=2):
    assert u % 2 == 1 and u >= 5 and v % 2 == 0 and v >= 6 and math.gcd(u, v) == 1
    E = u * (2 * v + 4)
    L = 3 * u * v + 1
    ind, r = gen(u, v, L)
    uinv = pow(u, -1, v)

    def num(i, j):
        return u * i + j * v

    def cell(n):
        i = (n * uinv) % v
        j, rem = divmod(n - u * i, v)
        assert rem == 0 and j >= 0
        return i, j

    def chi(i, j):
        return 0 if i < 0 else int(ind[num(i, j)])

    def N(i, j):
        return int(r[num(i, j)]) - chi(i - 1, j)

    F = []
    # STRIP (rows 0..u = KS set)
    for j in range(u + 1):
        for i in range(v):
            n = num(i, j)
            if n > 0 and bool(ind[n]) != ks(i, j):
                F.append(('STRIP', i, j)); break
    # ROWS (A.2')
    claim = rows_claim or claim_rows(u, v)
    for j in range(u + 1, 2 * u + 1):
        got = {i for i in range(v) if ind[num(i, j)]}
        if got != claim[j]:
            F.append(('ROW', j, sorted(got)[:6], sorted(claim[j])[:6]))
    # COUNTS (the table of Lemma A.2', with this reader's exact N(2, u+2m+1))
    j = u + 1
    if not (N(0, j) == 1 and N(1, j) == 1 and all(N(i, j) >= 2 for i in range(2, v))): F.append(('N', j))
    j = u + 2
    if any(N(i, j) != 1 + ((u - 1) // 2) * (i % 2 == 0 and i >= 2) + (v - 1 - i) // 2 for i in range(v)): F.append(('N', j))
    j = u + 3
    ok = N(0, j) == 2 and N(1, j) == 1 and N(2, j) >= 1 and N(v - 1, j) == 1
    ok &= all(N(i, j) == 0 for i in range(3, v - 2, 2)) and all(N(i, j) >= 2 for i in range(4, v - 1, 2))
    if not ok: F.append(('N', j))
    j = u + 4
    if any(N(i, j) != (v - i) // 2 + (i >= 1) + (i == v - 1) + (i % 2) + ((u - 3) // 2) * (i % 2 == 0 and i >= 2)
           for i in range(v)): F.append(('N', j))
    for m in range(3, (u - 1) // 2 + 1):
        j = u + 2 * m
        if not (all(N(i, j) >= 2 for i in range(v)) and N(v - 3, j) >= 3 and N(v - 2, j) >= 3 and N(v - 1, j) >= 2):
            F.append(('N', j))
    for m in range(2, (u - 3) // 2 + 1):
        j = u + 2 * m + 1
        ok = N(0, j) == m + 1 and N(1, j) == 1 and N(2, j) == (u - 2 * m - 1) // 2 + (m - 1)
        ok &= all(N(i, j) == 0 for i in range(3, v, 2)) and all(N(i, j) >= 2 for i in range(4, v, 2))
        if not ok: F.append(('N', j))
    j = 2 * u
    w = [(u + 1) // 2, 1, (u - 3) // 2, 0, 1, 0, 1][:min(7, v)]
    ok = [N(i, j) for i in range(min(7, v))] == w
    ok &= all(N(i, j) == 0 for i in range(7, v, 2)) and all(N(i, j) >= 2 for i in range(8, v, 2))
    if not ok: F.append(('N', j, [N(i, j) for i in range(min(7, v))]))
    # A.3'': list, named pairs, decomposition of every representation
    cells = {(i, jj) for jj in range(2 * u + 1, E // v + 2) for i in range(0, v, 2) if num(i, jj) < E}
    want = {(0, 2 * u + t) for t in range(1, 4 * u) if t * v < 4 * u} | \
           {(2, 2 * u + t) for t in range(1, 4 * u) if t * v < a3_two * u}
    if cells != want:
        F.append(('A3_LIST', sorted(cells - want)[:4], sorted(want - cells)[:4]))
    terms = np.flatnonzero(ind)
    info = {}
    for (i, jj) in sorted(cells):
        t = jj - 2 * u
        n = num(i, jj)
        reps = []
        for x in terms:
            if 2 * x >= n: break
            if ind[n - x]:
                (i1, j1), (i2, j2) = cell(int(x)), cell(int(n - x))
                if (i1 + i2, j1 + j2) == (i, jj): typ = 'A'
                elif (i1 + i2, j1 + j2) == (i + v, jj - u): typ = 'B'
                else: raise AssertionError('type split broken')
                reps.append((typ, (i1, j1), (i2, j2)))
        rs = {frozenset([p, q]) for (_, p, q) in reps}
        # the named pairs of the statements' table
        if i == 0 and t % 2:
            named = [((i1, t), (v - i1, u)) for i1 in range(1, v, 2)]; wn = v // 2
        elif i == 0:
            named = [((1, j1), (v - 1, u + t - j1)) for j1 in range(t, u, 2)]; wn = (u + 1 - t) // 2
        elif t % 2:
            named = [((i1, t), (v + 2 - i1, u)) for i1 in range(3, v, 2)]; wn = v // 2 - 1
        else:
            named = [((1, j1), (1, 2 * u + t - j1)) for j1 in range(t, u, 2)]; wn = (u + 1 - t) // 2
        nn = sum(1 for p, q in named if frozenset([p, q]) in rs)
        nB = sum(1 for rep in reps if rep[0] == 'B')
        info[(i, jj)] = (t, nn, nB, len(reps))
        if nn != wn or wn < 2 or ind[n] or int(r[n]) != len(reps):
            F.append(('A3_NAMED', (i, jj), nn, wn, int(r[n])))
        # the statements: at (2, 2u+t), t even, 'no type-(B) pair exists'; this reader: exactly [t >= 4],
        # the pair (v-1, u+3) + (3, t-3)
        if i == 2 and t % 2 == 0 and nB != (1 if t >= 4 else 0):
            F.append(('A3_B_AT_2', (i, jj), nB))
    # (E<), E_last
    ev = {n for n in range(2, E, 2) if ind[n]}
    exp = {v + 2 * u * q for q in range(v // 2 + 1)}
    if ev != exp: F.append(('E<', sorted(ev - exp)[:4], sorted(exp - ev)[:4]))
    if not ind[E]: F.append(('ELAST',))
    # CD
    cd = [int(r[E - 2 * v * k]) for k in range(u)]
    if cd != [min(k + 1, u - k) + (k == u - 1) for k in range(u)]: F.append(('CD', cd))
    # OS
    os_ = [int(r[E - 2 * u * k]) for k in range(v + 2)]
    if os_ != [os_law(u, v, k) for k in range(v + 2)]: F.append(('OS', os_))
    # earlier even terms isolated (Prop 9.4)
    for q in range(1, v // 2 + 1):
        e = v + 2 * u * q
        if r[e] != 1 or any(r[e - 2 * v * k] != 0 for k in range(1, e // (2 * v) + 1) if e - 2 * v * k > 0):
            F.append(('ISO', q)); break
    return F, info


def run(pairs, label):
    tot = nf = 0
    nb4 = 0
    for (u, v) in pairs:
        f, info = check(u, v)
        tot += 1
        nb4 += sum(1 for (i, jj), (t, nn, nB, nr) in info.items() if i == 2 and t % 2 == 0 and t >= 4 and nB == 1)
        if f:
            nf += 1; print('FAIL u=%d v=%d %s' % (u, v, f[:3]), flush=True)
    print('%s: pairs=%d failing=%d; cells (2,2u+t), t even >= 4, with exactly one type-B pair: %d' % (label, tot, nf, nb4))


def main():
    mode = sys.argv[1]
    if mode == 'lt':
        a, b = int(sys.argv[2]), int(sys.argv[3])
        run([(u, v) for u in range(a, b + 1, 2) for v in range(6, u, 2) if math.gcd(u, v) == 1], 'LT u=%d..%d, v in [6,u)' % (a, b))
    elif mode == 'smallv':
        vl = [int(x) for x in sys.argv[2].split(',')]; umax = int(sys.argv[3])
        run([(u, v) for v in vl for u in range(5, umax + 1, 2) if u > v and math.gcd(u, v) == 1],
            'SMALLV v in %s, v < u <= %d' % (vl, umax))
    elif mode == 'gt':
        a, b = int(sys.argv[2]), int(sys.argv[3])
        run([(u, v) for u in range(a, b + 1, 2) for v in range(u + 1, 6 * u + 1) if v % 2 == 0 and math.gcd(u, v) == 1],
            'GT u=%d..%d, v in (u,6u]' % (a, b))
    elif mode == 'mutants':
        c = claim_rows(29, 6); c[58] = {1, 4}
        print('mutant R_2u={1,4} (29,6):', check(29, 6, rows_claim=c)[0][:2])
        print('mutant (2,2u+t) to 4u/v (29,6):', check(29, 6, a3_two=4)[0][:2])
        c = claim_rows(13, 10); c[16] = {1}
        print('mutant R_u+3={1} (13,10):', check(13, 10, rows_claim=c)[0][:2])
    elif mode == 'show':
        u, v = int(sys.argv[2]), int(sys.argv[3])
        f, info = check(u, v)
        print('u=%d v=%d fails=%s' % (u, v, f))
        for c, (t, nn, nB, nr) in sorted(info.items()):
            print('  cell %s t=%d named=%d typeB=%d r=%d' % (c, t, nn, nB, nr))


if __name__ == '__main__':
    main()
