#!/bin/sh
# Reduced runs: a slice of every row of README.md (a few pairs each, or the whole run where it is already fast),
# compared with the stored output in out/record/ or, for slices the stored files do not contain, with the pair count
# computed here independently and the program's own failure count. Exits non-zero on any mismatch. About 1 minute.
# Needs: a C compiler (cc), python3 with numpy.   Usage: ./run_reduced.sh
here="$(cd "$(dirname "$0")" && pwd)"; cd "$here" || exit 1
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build out/reduced
cc -O2 -shared -fPIC -o build/genlib.so src/genlib.c &&
cc -O2 -o build/ugen_bin src/ugen_bin.c &&
cc -O2 -o build/ugen_terms src/ugen_terms.c || { echo "build failed"; exit 2; }
P="python3 -B"; bad=0
strip() { sed -E 's/, [0-9]+s$//; /^python3 -I check/d' "$1"; }
run() { name="$1"; shift; ( cd py && "$@" ) > "out/reduced/$name.txt" 2>&1; }
ok()  { echo "SAME       $1"; }
no()  { echo "DIFFERENT  $1  ($2)"; bad=1; }

# whole output equal to the stored file
same_whole() {  # name stored-file
  if [ "$(strip "out/reduced/$1.txt" | md5)" = "$(strip "$2" | md5)" ]; then ok "$1"; else no "$1" "differs from $2"; fi
}
# every line of the slice (except TOTAL) appears in the stored file
lines_in() {    # name stored-file
  strip "$2" > build/_stored.txt; strip "out/reduced/$1.txt" | grep -v '^TOTAL' > build/_slice.txt
  n=$(wc -l < build/_slice.txt | tr -d ' ')
  miss=$(grep -vxFf build/_stored.txt build/_slice.txt | wc -l | tr -d ' ')
  if [ "$n" -gt 0 ] && [ "$miss" = 0 ]; then ok "$1 ($n lines found in $2)"; else no "$1" "$miss of $n lines not in $2"; fi
}
# pair count equals the independently computed one, and no failures
count_is() {    # name expected-pairs
  if grep -q "pairs[ =]$2[;,]\? *.*failing[= ]0\|^pairs $2; failures per clause {} (none)\|TOTAL $2 pairs, 0 failing\|pairs=$2 failing=0" "out/reduced/$1.txt"; then ok "$1 ($2 pairs, none failing)"; else no "$1" "expected $2 pairs and no failures: $(tail -1 out/reduced/$1.txt)"; fi
}
cnt() { python3 -B -c "$1"; }

# 1. u < v sweeps: u = 5..9 (v <= 500) and u = 53..55 (v <= 300)
run r1 $P sweep_u_lt_v.py sweep 5 9 500;    lines_in r1 out/record/sweep_u_lt_v_5_51_500.txt
run r2 $P sweep_u_lt_v.py sweep 53 55 300;  lines_in r2 out/record/sweep_u_lt_v_53_101_300.txt
# 2. first program, v < u / small v / v > u
run r3 $P sweep_first.py sweep 7 21 lt 0;       count_is r3 "$(cnt 'import math;print(sum(1 for u in range(7,22,2) for v in range(6,u,2) if math.gcd(u,v)==1))')"
run r4 $P sweep_first.py smallv 6,8,10,12 101;  count_is r4 "$(cnt 'import math;print(sum(1 for v in (6,8,10,12) for u in range(5,102,2) if u>v and math.gcd(u,v)==1))')"
run r5 $P sweep_first.py sweep 5 11 gt 200;     count_is r5 "$(cnt 'import math;print(sum(1 for u in range(5,12,2) for v in range(u+1,201) if v%2==0 and math.gcd(u,v)==1))')"
# 3. second program, first test set: whole 'main', 'big', 'u3'; slice of 'ext'
run r6 $P second_a.py main;  same_whole r6 out/record/second_a_main.txt
run r7 $P second_a.py big;   same_whole r7 out/record/second_a_big.txt
run r8 $P second_a.py u3;    same_whole r8 out/record/second_a_u3.txt
run r9 $P second_a.py ext 9; count_is r9 "$(cnt 'import math;print(sum(1 for u in range(5,10,2) for v in range(6*u+1,601) if v%2==0 and math.gcd(u,v)==1))')"
# 4. second program, second test set (both orders)
run r10 $P second_b.py gt 5 9;          count_is r10 "$(cnt 'import math;print(sum(1 for u in range(5,10,2) for v in range(u+1,6*u+1) if v%2==0 and math.gcd(u,v)==1))')"
run r11 $P second_b.py lt 5 21;         count_is r11 "$(cnt 'import math;print(sum(1 for u in range(5,22,2) for v in range(6,u,2) if math.gcd(u,v)==1))')"
run r12 $P second_b.py smallv 6,8 61;   count_is r12 "$(cnt 'import math;print(sum(1 for v in (6,8) for u in range(5,62,2) if u>v and math.gcd(u,v)==1))')"
# 5. lattice formula: whole fit and blind runs (fast), second program's 20 pairs, and a smaller slice
run r13 $P lattice.py fit 5 21 60;      same_whole r13 out/record/lattice_fit.txt
run r14 $P lattice.py blind 23 41 60;   same_whole r14 out/record/lattice_blind.txt
run r15 $P lattice_second.py;           same_whole r15 out/record/lattice_second.txt
run r16 $P lattice.py fit 5 9 60;       if grep -q ' 0 wrong, 0 pairs with an exception' out/reduced/r16.txt; then ok "r16 lattice slice (no discrepancy): $(cat out/reduced/r16.txt)"; else no r16 "$(cat out/reduced/r16.txt)"; fi
# 6. u = 5 and u = 3
run r17 $P u5_all.py;   same_whole r17 out/record/u5_all.txt
exit $bad
