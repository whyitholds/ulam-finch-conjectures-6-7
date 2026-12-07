#!/bin/sh
# Full runs: every count of the remark, from scratch. One thread, about 10 minutes in all on a laptop (see README.md for each step).
# Output: out/rerun/<step>.txt, one file per step, and out/rerun/TIMES.txt (seconds per step).
# Then each rerun output is compared with the stored one in out/record/ (lines compared with their timing fields removed).
# Needs: a C compiler (cc), python3 with numpy.   Usage: ./run_full.sh
set -u
here="$(cd "$(dirname "$0")" && pwd)"; cd "$here" || exit 1
export PYTHONDONTWRITEBYTECODE=1
mkdir -p build out/rerun
cc -O2 -shared -fPIC -o build/genlib.so src/genlib.c &&
cc -O2 -o build/ugen_bin src/ugen_bin.c &&
cc -O2 -o build/ugen_terms src/ugen_terms.c || { echo "build failed"; exit 2; }
: > out/rerun/TIMES.txt
step() {   # step NAME COMMAND...   (cwd = py/)
  name="$1"; shift
  t0=$(date +%s)
  ( cd py && "$@" ) > "out/rerun/$name.txt" 2>&1
  t1=$(date +%s)
  echo "$name $((t1 - t0)) s   [$*]" >> out/rerun/TIMES.txt
  echo "done $name ($((t1 - t0)) s)"
}
P="python3 -B"
step sweep_u_lt_v_5_51_500      $P sweep_u_lt_v.py sweep 5 51 500
step sweep_u_lt_v_53_101_300    $P sweep_u_lt_v.py sweep 53 101 300
step sweep_first_lt_7_151       $P sweep_first.py sweep 7 151 lt 0
step sweep_first_smallv_701     $P sweep_first.py smallv 6,8,10,12 701
step sweep_first_gt_5_61_200    $P sweep_first.py sweep 5 61 gt 200
step second_a_main              $P second_a.py main
step second_a_ext               $P second_a.py ext
step second_a_big               $P second_a.py big
step second_a_u3                $P second_a.py u3
step second_b_gt                $P second_b.py gt 5 41
step second_b_lt                $P second_b.py lt 5 61
step second_b_smallv            $P second_b.py smallv 6,8,10 301
step lattice_fit                $P lattice.py fit 5 21 60
step lattice_blind              $P lattice.py blind 23 41 60
step lattice_second             $P lattice_second.py
step u5_all                     $P u5_all.py
# the count 631 = distinct pairs with v < u in the three second_b runs above (335 + 363 - 67 shared)
step second_b_distinct          $P -c "
import math
A={(u,v) for u in range(5,62,2) for v in range(6,u,2) if math.gcd(u,v)==1}
B={(u,v) for v in (6,8,10) for u in range(5,302,2) if u>v and math.gcd(u,v)==1}
print('lt', len(A), 'smallv', len(B), 'shared', len(A&B), 'distinct', len(A|B))"

echo "---- comparison with the stored outputs (timing fields removed) ----"
strip() { sed -E 's/, [0-9]+s$//; /^python3 -I check/d' "$1"; }
bad=0
for f in out/record/*.txt; do
  n=$(basename "$f")
  a=$(strip "$f"); b=$(strip "out/rerun/$n")
  # the stored ext output also holds two lines of an older control run; only its EXT line is compared
  if [ "$n" = second_a_ext.txt ]; then a=$(echo "$a" | grep '^EXT'); b=$(echo "$b" | grep '^EXT'); fi
  if [ "$a" = "$b" ]; then echo "SAME       $n"; else echo "DIFFERENT  $n"; bad=1; fi
done
exit $bad
