# A Lean 4 check of Lemma 2.1

`TwoTypes.lean` uses core Lean 4.35.0 only (no libraries). `lake build` in this folder checks it, and it prints the axioms each theorem uses: `propext` and `Quot.sound`, and for `typeB_bounds` also `Classical.choice`.

What it proves:
- `two_types` is the case split of Lemma 2.1 for j ≥ 0.
  - Let u and v be coprime natural numbers, in either order. It assumes nothing on parity, on membership in the sequence or on distinctness.
  - Let (u·i₁ + j₁·v) + (u·i₂ + j₂·v) = u·i + j·v, with i, i₁, i₂ < v and j, j₁, j₂ ≥ 0.
  - Then either i₁ + i₂ = i and j₁ + j₂ = j (type A), or i₁ + i₂ = i + v, j₁ + j₂ = j − u and i ≤ v − 2 (type B).
- `two_types_of_lt`: if j < u, only type A occurs.
- `two_types_of_le`: if j ≤ u, a representation of type B has j = u and both summands in row 0. This is the first half of the step in the proof of Lemma 2.2 that uses Lemma 2.1.
- `typeB_bounds`: in type B, both rows are at most j − u and both columns exceed i.
- `lem_split_paper`: an earlier wording of Lemma 2.1, under extra hypotheses (u ≥ 3 odd, v > u even, j ≥ u + 1).

What it does not prove: the rows j < 0 of Lemma 2.1, and its clause that r(n) = 0 when j < 0; the rest of the proof of Lemma 2.2.
