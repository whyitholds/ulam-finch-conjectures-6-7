# Programs behind the "Computational cross-checks" remark

The remark says that independent programs generated the sequence U(u, v) exactly from its definition (the next term is the least number larger than the last term that is a sum of two distinct earlier terms in exactly one way) and compared it with the statements of the note. This folder holds those programs, the commands that give each count in the remark, and the output files.

Everything is small: C for the sequence generators, Python (with numpy) for the checks. One thread, no data files. You need `cc` and `python3` with `numpy`.

    ./run_reduced.sh     # a slice of every row below, compared with the stored outputs; about 1 minute; exit status 1 on any mismatch
    ./run_full.sh        # every row in full; about 6 minutes; writes out/rerun/ and compares with out/record/

## Layout

- `src/genlib.c` — generator used by `sweep_first.py` and `lattice.py` (shared library called from Python).
- `src/ugen_bin.c`, `src/ugen_terms.c` — a second, separately written generator (recounts the representations at every step); used by `second_a.py`, `second_b.py`, `lattice_second.py`.
- `py/sweep_u_lt_v.py` — first program, seeds u < v (the sweeps of 4572 and 2275 pairs).
- `py/sweep_first.py` — first program, both orders of the seeds (the sweeps of 2201, 1086 and 1978 pairs).
- `py/second_a.py`, `py/second_b.py` — the second program's two test sets (4452 pairs; 1516 pairs).
- `py/lattice.py` — the lattice formula: fitted, then tested on new pairs.
- `py/lattice_second.py` — a separate recount of the lattice formula at 2981 points on 20 pairs.
- `py/u5_check.py`, `py/u5_all.py` — u = 5 (118 values of v).
- `out/record/` — the stored outputs from the original runs (October 2026).
- `out/rerun/` — outputs of a fresh `run_full.sh` (7 December 2026); `out/rerun/TIMES.txt` has the seconds per step.

## Counts of the remark

Times are wall-clock seconds of the fresh full run on one laptop core. All commands run from `py/` after the C files are built (`run_full.sh` builds them into `build/`). "Reproduced" is what the fresh run printed; every row below is SAME as the remark and as the stored output (`run_full.sh` ends with a file-by-file comparison).

| Count in the remark | What it is | Program and command (from `py/`) | Stored output | Reproduced | Time |
|---|---|---|---|---|---|
| 4572 pairs | u < v, odd u = 5..51, even v <= 500 | `python3 -B sweep_u_lt_v.py sweep 5 51 500` | `out/record/sweep_u_lt_v_5_51_500.txt` | `TOTAL 4572 pairs, 0 failing` | 91 s |
| 2275 pairs | u < v, odd u = 53..101, even v <= 300 | `python3 -B sweep_u_lt_v.py sweep 53 101 300` | `out/record/sweep_u_lt_v_53_101_300.txt` | `TOTAL 2275 pairs, 0 failing` | 106 s |
| 2201 pairs | v < u, odd u = 7..151 | `python3 -B sweep_first.py sweep 7 151 lt 0` | `out/record/sweep_first_lt_7_151.txt` | `pairs 2201; failures per clause {} (none)` | 11 s |
| 1086 pairs | v in {6, 8, 10, 12}, odd u <= 701, u > v | `python3 -B sweep_first.py smallv 6,8,10,12 701` | `out/record/sweep_first_smallv_701.txt` | `pairs 1086; ... (none)` | 17 s |
| 1978 pairs | v > u, u = 5..61, v <= 200 | `python3 -B sweep_first.py sweep 5 61 gt 200` | `out/record/sweep_first_gt_5_61_200.txt` | `pairs 1978; ... (none)` | 6 s |
| 4452 pairs (second program) | = 885 + 3551 + 16 | three commands, next three rows | | 885 + 3551 + 16 = 4452 | 8 + 104 + 2 s |
| 885 | u = 5..41, u < v <= 6u | `python3 -B second_a.py main` | `out/record/second_a_main.txt` | `MAIN TOTAL pairs=885 failing=0` | 8 s |
| 3551 | u = 5..41, 6u < v <= 600 | `python3 -B second_a.py ext` (see note 1) | `out/record/second_a_ext.txt` | `EXT ... pairs=3551 failing=0` | 104 s |
| 16 | 16 chosen pairs with v up to 2004 | `python3 -B second_a.py big` | `out/record/second_a_big.txt` | `BIG TOTAL pairs=16 failing=0` | 2 s |
| 1516 pairs, 631 with v < u (second program) | = 885 + 631; 631 = 335 + 363 - 67 shared | `python3 -B second_b.py gt 5 41`, `... lt 5 61`, `... smallv 6,8,10 301`, and the union count in `run_full.sh` (see note 2) | `out/record/second_b_gt.txt`, `_lt.txt`, `_smallv.txt` | 885, 335, 363; distinct v < u: 631; 885 + 631 = 1516 | 8 + 2 + 10 s |
| 199 pairs / 51 739 points | lattice formula, fitted on o <= 21 | `python3 -B lattice.py fit 5 21 60` | `out/record/lattice_fit.txt` | `199 pairs ... 51739 cells: 0 wrong` | under 1 s |
| 228 pairs / 140 567 points | the same formula, tested on o = 23..41 | `python3 -B lattice.py blind 23 41 60` (see note 3) | `out/record/lattice_blind.txt` | `228 pairs ... 140567 cells: 0 wrong` | under 1 s |
| 2981 points on 20 pairs | separate recount of the formula | `python3 -B lattice_second.py` (see note 4) | `out/record/lattice_second.txt` | 20 pairs with 0 wrong, 2981 points in all | 1 s |
| 118 (u = 5) | even v in [6, 300] coprime to 5 | `python3 -B u5_all.py` | `out/record/u5_all.txt` | `u=5: 118 even v ...; failures: 0` | 8 s |
| 99 (u = 3) | admissible v <= 300 where the countdown formula fails | `python3 -B second_a.py u3` | `out/record/second_a_u3.txt` | `u=3: 99 admissible v ...` | under 1 s |

## Notes

1. The stored `second_a_ext.txt` came from a command that was not kept. `second_a.py ext` is a mode added to reproduce it; it gives the same count and the same verdict. The stored file also has two older lines for u = 3 that the added mode does not print; `run_full.sh` compares only its `EXT` line.
2. The number 631 (distinct pairs with v < u among the two second-program runs `lt` and `smallv`) was originally printed by a one-off command that was not kept. `run_full.sh` counts it with a short union of the two lists of pairs (`out/rerun/second_b_distinct.txt`). It has no stored counterpart.
3. The formula was frozen before the second run. `lattice.py blind` is the same code as `fit` on a different range; the original run was checked against a hash of the script, which is dropped here.
4. The lattice file lists 22 lines: 20 pairs checked against the formula, then two deliberately wrong versions of the formula (marked `mut=plateau+1`) that must, and do, fail. The 2981 points are the 20 pairs' cells.
5. Stored outputs for the sweeps carry per-line timings and `second_a_main.txt` an old timing line; the comparisons ignore them.

## What a slice (run_reduced.sh) checks

- 4572 / 2275: the lines for u = 5..9 and u = 53..55 must appear in the stored files.
- 2201 / 1086 / 1978: a small slice; its pair count must equal the count computed independently in the script, and it must report no failures. (The stored files hold only the totals.)
- 885, 16, 99, 118, 199, 228, 2981: the whole run, fast enough to repeat; the output must equal the stored file.
- 3551: the slice u = 5..9; pair count and failures as above.
- 1516: slices of the three runs; pair count and failures as above.

A checking run that reports a failure prints the pair and the clause. No run in this folder has printed a failure of the statements.
