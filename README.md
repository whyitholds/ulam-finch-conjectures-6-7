# Finch's Conjectures 6 and 7 below u(2v+4), and a countdown at the largest predicted even term

Andrei Shostka. 7 December 2026.

## What the note proves

Take an odd u ≥ 5 and an even v ≥ 6 with no common factor. Start Ulam's rule from the two numbers u and v, in either order: a number joins the sequence when it is a sum of two distinct earlier terms in exactly one way.
- The note proves by hand that the even terms below u(2v+4) are exactly v + 2uq for 0 ≤ q ≤ v/2, and that u(2v+4) is a term. This is the part below u(2v+4) of Finch's Conjectures 6 and 7.
- It also counts the representations of every number on a lattice of integers around u(2v+4). Along the step 2v, over the last (u+1)/2 steps, these counts go down by one at each step, to 1 at the term u(2v+4) itself.
- The proofs use no computation. The programs here are cross-checks.

## What is in this repository

- **`finch_6_7_note.pdf`: the note, 12 pages.**
  - Its source is `finch_6_7_note.tex` with `refs.bib`.
  - `SOURCE_DATE_EPOCH=1796342400 tectonic -X compile finch_6_7_note.tex` rebuilds the PDF here byte for byte.
- **`code/`: the programs behind the note's remark on computational cross-checks.**
  - `code/README.md` maps each count of that remark to its program, command and stored output, with the measured times.
  - `code/run_reduced.sh` reruns a slice of every count, in about a minute, and compares it with the stored outputs.
  - `code/run_full.sh` reruns every count in full, in about six minutes.
- **`lean/`: a check of Lemma 2.1 in the Lean 4 proof assistant.**
  - It covers the lemma's split of a representation into two types, for j ≥ 0.
  - It also covers the first half of the step in the proof of Lemma 2.2 that uses the lemma.
  - `lean/README.md` says what it does not cover.
  - It uses core Lean only, with no libraries. `lake build` in that folder runs it, and it prints the axioms each theorem uses.

## Other copies

- Zenodo, deposited 7 December 2026: DOI [10.5281/zenodo.24944387](https://doi.org/10.5281/zenodo.24944387) (every version: [10.5281/zenodo.24944386](https://doi.org/10.5281/zenodo.24944386)). Its `finch_6_7_note.pdf` is byte-identical to the file here, and its zip archive holds this repository at the commit ec38b18.

## How this note was checked

The note's section 'Use of AI tools' says how its proofs were checked. These checks were added on 7 December 2026.
- **A blind read of what the note says about the three preprints it cites as independent work.** A fresh model reader got the passages that cite them and the three preprints themselves. Its copy held one planted error, a widened range.
  - The reader found the planted error, with the right range and theorem numbers.
  - Of 22 statements about that work, it read 18 as right, 2 as narrower than his text, 1 as wider and 1 as not decidable from its folder.
  - All were corrected. The same reader then read the 20 changed statements again and found all of them right.
- **The programs.** `code/run_reduced.sh` and `code/run_full.sh` were run from a copy of the released folder. Every count of the remark came out the same. The reduced check failed, as it should, when one stored count was changed.
- **The Lean file** was compiled with Lean 4.35.0. A fresh model reader then compared it with Lemmas 2.1 and 2.2, blind. Its copy held one planted error, a weakened bound, and the reader found it.
  - It found the main theorem the same as the lemma, or stronger, on every clause for j ≥ 0.
  - It found that one theorem, an earlier wording of the lemma, carries hypotheses the lemma does not have, and two comments that said more than the file. The comments were corrected; the code is unchanged.
- **Who produced what.** A fresh model reader traced every statement and proof of the note to the session that first produced it.
  - All of them were written in the author's sessions by 25 October 2026. A second AI system, OpenAI's GPT, first saw them a day later. The note's section 'Use of AI tools' now says what that system did.
  - One sentence in the proof of Lemma 4.1 was worded wrongly, as that system had pointed out in November. It named a value of t that does not exist for u = 5 and v ≥ 12. The sentence is corrected, and nothing else in the proof changes.

## Files and their SHA-256

- `finch_6_7_note.pdf`: `c2c18b8c4b8b03cb6381067123947203db7c2e77250adacb162a55c30313447f`
- `finch_6_7_note.tex`: `5021ea6af66eaaa044fbc15745dfb2d57429aa8580c335707d7fa26fec615afd`
- `refs.bib`: `c925525063134d5a0176f99b0b8143e9f5853186ae2a433f618656502862fddf`
- `lean/TwoTypes.lean`: `9c32706a22d0f8fea89099eb9b8b840364b7339c6788e302e33c2de88bbba88c`
