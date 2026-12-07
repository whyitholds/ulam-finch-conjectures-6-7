"""Check of Corollary 9.5 of the companion paper: an independent exact Ulam generator (pair-count by
direct recount, no shared code) and the corollary's numbers at u = 5."""
import sys
from math import gcd

def ulam(a, b, N):
    """Exact U(a,b) on [1,N] with r(n) for every n <= N (r = #unordered pairs of distinct earlier terms)."""
    isU = bytearray(N + 1); isU[a] = isU[b] = 1
    terms = [a, b]
    r = [0] * (N + 1)
    for n in range(1, N + 1):
        # direct recount of r(n) from the terms below n
        c = 0
        for x in terms:
            if 2 * x >= n: break
            if isU[n - x]: c += 1
        r[n] = c
        if n > b and c == 1:
            isU[n] = 1; terms.append(n)
    return isU, r

def reps(n, isU):
    return [(x, n - x) for x in range(1, (n + 1) // 2) if isU[x] and isU[n - x]]

def KS(i, j):
    return (i == 1) or (j == 1) or (i >= 3 and j >= 3 and i % 2 == 1 and j % 2 == 1)

def check(v, verbose=False):
    u = 5
    El = 10 * v + 20
    N = 30 * v
    isU, r = ulam(u, v, N)
    bad = []
    # rows 0..5 = KS set (paper coordinates n = 5i + jv, 0<=i<v)
    for j in range(0, 6):
        for i in range(0, v):
            n = 5 * i + j * v
            if n == 0: continue
            if bool(isU[n]) != KS(i, j): bad.append(('strip', i, j, n))
    # rows 6..10 list (paper: (j,i) in {(6,0),(7,v-1),(8,1),(8,v-1),(10,1),(10,4),(10,5)}), row 9 empty
    want = {(6, 0), (7, v - 1), (8, 1), (8, v - 1), (10, 1), (10, 4), (10, 5)}
    got = set()
    for j in range(6, 11):
        for i in range(0, v):
            n = 5 * i + j * v
            if n <= N and isU[n]: got.add((j, i))
    rows610 = (got == want)
    # (E<)
    ev = [n for n in range(1, El) if isU[n] and n % 2 == 0]
    Elt = (ev == [v + 10 * q for q in range(0, v // 2 + 1)])
    # E_last a term, countdown
    cd = [r[El - 2 * v * k] for k in range(5)]
    cdreps = [reps(El - 2 * v * k, isU) for k in range(5)]
    # predicted reps
    def cell(i, j): return 5 * i + j * v
    pred = []
    for k in range(5):
        P = []
        for j in range(max(1, 5 - 2 * k), min(5, 9 - 2 * k) + 1):
            if j % 2: x, y = cell(1, j), cell(3, 10 - 2 * k - j); P.append((min(x, y), max(x, y)))
        if k == 4: P.append((v, v + 20))
        pred.append(sorted(P))
    repsok = all(sorted(cdreps[k]) == pred[k] for k in range(5))
    # earlier even terms
    earl = True
    for q in range(1, v // 2 + 1):
        e = v + 10 * q
        if reps(e, isU) != [(5, e - 5)]: earl = False
        k = 1
        while e - 2 * v * k >= 1:
            if r[e - 2 * v * k] != 0: earl = False
            k += 1
    # first even term above E_last; rebirth claims
    nxt = next(n for n in range(El + 1, N + 1) if isU[n] and n % 2 == 0)
    R = 19 * v + 10
    rb = [r[R - 2 * v * k] for k in range(5)]
    rbpred = [1, 2, (v + 10) // 4, v // 2 + 3, (3 * v + 2) // 4]
    return dict(v=v, strip_bad=len(bad), rows610=rows610, got=sorted(got) if not rows610 else None,
                Elt=Elt, Elast_term=bool(isU[El]), cd=cd, repsok=repsok, earlier=earl,
                next_even=nxt, next_is_19v10=(nxt == R), reps_next=reps(R, isU), rb=rb, rbok=(rb == rbpred))

if __name__ == '__main__':
    vs = [int(x) for x in sys.argv[1:]]
    for v in vs:
        d = check(v)
        print(d)
