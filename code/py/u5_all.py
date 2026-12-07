import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import gcd
import u5_check
from u5_check import check, ulam
vs = [v for v in range(6, 301, 2) if gcd(v, 5) == 1]
keys = ['strip_bad', 'rows610', 'Elt', 'Elast_term', 'repsok', 'earlier', 'next_is_19v10', 'rbok']
fails = []
for v in vs:
    d = check(v)
    ok = d['strip_bad'] == 0 and all(d[k] for k in keys[1:]) and d['cd'] == [1, 2, 3, 2, 2] \
         and d['reps_next'] == [(6 * v - 5, 13 * v + 15)]
    if not ok: fails.append((v, d))
print('u=5: %d even v in [6,300] coprime to 5; failures: %d' % (len(vs), len(fails)))
for f in fails[:5]: print(f)
# negative controls
for v in (2, 4):
    a, b = min(5, v), max(5, v); El = 10 * v + 20
    isU, r = ulam(a, b, 40 * max(v, 5))
    ev = [n for n in range(1, El) if isU[n] and n % 2 == 0]
    print('control u=5 v=%d: (E<) %s; E_last=%d term %s' % (v, ev == [v + 10 * q for q in range(v // 2 + 1)], El, bool(isU[El])))
for v in (8, 40, 44):
    El = 3 * (2 * v + 4); isU, r = ulam(3, v, 30 * v)
    ev = [n for n in range(1, El) if isU[n] and n % 2 == 0]
    print('control u=3 v=%d: (E<) %s (extra %s)' % (v, ev == [v + 6 * q for q in range(v // 2 + 1)], sorted(set(ev) - set(v + 6 * q for q in range(v // 2 + 1)))[:3]))
# mutant: KS set without the (i,1) family -> strip check must fail
u5_check.KS = lambda i, j: (i == 1) or (i >= 3 and j >= 3 and i % 2 and j % 2) or (i, j) == (0, 1)
d = check(22); print('mutant KS (no (i,1) family) at v=22: strip_bad =', d['strip_bad'])
