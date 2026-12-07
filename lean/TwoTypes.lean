/-
  Lean 4 check of Lemma 2.1 of the note "Finch's Conjectures 6 and 7 below
  u(2v+4), and a countdown at the largest predicted even term" ("Two types of
  representations"), its case split into types (A) and (B), and of the
  congruence step in the proof of Lemma 2.2 (the rows 0 to u).

  Core Lean 4 only: no Mathlib, no Batteries. README.md in this folder says
  what the file covers and what it does not.
-/

namespace TwoTypes

/-- **Two types of representations** (general form).

Let `gcd(u, v) = 1`, let `i < v`, and let `i₁, i₂ < v`, `j₁, j₂` be natural
numbers with `(u*i₁ + j₁*v) + (u*i₂ + j₂*v) = u*i + j*v`. Then either
(A) `i₁ + i₂ = i` and `j₁ + j₂ = j`, or
(B) `i₁ + i₂ = i + v` and `j₁ + j₂ + u = j`, and in case (B) `i + 2 ≤ v`
(that is, `i ≤ v - 2`).

No hypothesis on `j`, on the positivity of `u`, `v`, on distinctness of the
two summands, or on their membership in the Ulam sequence is needed. -/
theorem two_types {u v i j i₁ i₂ j₁ j₂ : Nat}
    (hcop : Nat.Coprime u v)
    (hi : i < v) (hi₁ : i₁ < v) (hi₂ : i₂ < v)
    (hsum : (u * i₁ + j₁ * v) + (u * i₂ + j₂ * v) = u * i + j * v) :
    (i₁ + i₂ = i ∧ j₁ + j₂ = j) ∨
    (i₁ + i₂ = i + v ∧ j₁ + j₂ + u = j ∧ i + 2 ≤ v) := by
  have hv : 0 < v := by omega
  have hvu : Nat.Coprime v u := Nat.Coprime.symm hcop
  -- Collect the columns and the rows: u*(i₁+i₂) + (j₁+j₂)*v = u*i + j*v.
  have h : u * (i₁ + i₂) + (j₁ + j₂) * v = u * i + j * v := by
    rw [Nat.mul_add u i₁ i₂, Nat.add_mul j₁ j₂ v]; omega
  by_cases hle : i ≤ i₁ + i₂
  · -- Write i₁ + i₂ = i + d; then v ∣ u*d, hence v ∣ d, and d ∈ {0, v}.
    obtain ⟨d, hd⟩ := Nat.exists_eq_add_of_le hle
    have e1 : u * (i₁ + i₂) = u * i + u * d := by
      rw [hd]; exact Nat.mul_add u i d
    have h' : u * d + (j₁ + j₂) * v = j * v := by omega
    have hdvd : v ∣ u * d := by
      have hj : v ∣ u * d + (j₁ + j₂) * v := h' ▸ Nat.dvd_mul_left v j
      exact (Nat.dvd_add_left (Nat.dvd_mul_left v (j₁ + j₂))).mp hj
    obtain ⟨c, hc⟩ := hvu.dvd_of_dvd_mul_left hdvd
    match c, hc with
    | 0, hc =>
      -- d = 0: type (A).
      left
      have hd0 : d = 0 := by rw [hc]; exact Nat.mul_zero v
      rw [hd0, Nat.mul_zero, Nat.zero_add] at h'
      exact ⟨by omega, Nat.eq_of_mul_eq_mul_right hv h'⟩
    | 1, hc =>
      -- d = v: type (B).
      right
      have hdv : d = v := by rw [hc]; exact Nat.mul_one v
      rw [hdv] at h' hd
      have h'' : (u + (j₁ + j₂)) * v = j * v := by
        rw [Nat.add_mul u (j₁ + j₂) v]; exact h'
      have hj := Nat.eq_of_mul_eq_mul_right hv h''
      exact ⟨hd, by omega, by omega⟩
    | c + 2, hc =>
      -- d ≥ 2v is impossible, as i₁ + i₂ ≤ 2v - 2.
      exfalso
      rw [Nat.mul_add v c 2] at hc
      omega
  · -- i₁ + i₂ < i: write i = i₁ + i₂ + (k + 1); then v ∣ u*(k+1), hence
    -- v ≤ k + 1 ≤ i < v, a contradiction.
    exfalso
    obtain ⟨k, hk⟩ := Nat.exists_eq_add_of_lt (Nat.lt_of_not_le hle)
    have e1 : u * i = u * (i₁ + i₂) + u * (k + 1) := by
      rw [hk, Nat.add_assoc (i₁ + i₂) k 1]; exact Nat.mul_add u (i₁ + i₂) (k + 1)
    have h' : (j₁ + j₂) * v = u * (k + 1) + j * v := by omega
    have hdvd : v ∣ u * (k + 1) := by
      have hj : v ∣ u * (k + 1) + j * v := h' ▸ Nat.dvd_mul_left v (j₁ + j₂)
      exact (Nat.dvd_add_left (Nat.dvd_mul_left v j)).mp hj
    have hk1 : v ≤ k + 1 :=
      Nat.le_of_dvd (Nat.succ_pos k) (hvu.dvd_of_dvd_mul_left hdvd)
    omega

/-- If the row `j` of the target is below `u`, only type (A) occurs. -/
theorem two_types_of_lt {u v i j i₁ i₂ j₁ j₂ : Nat}
    (hcop : Nat.Coprime u v)
    (hi : i < v) (hi₁ : i₁ < v) (hi₂ : i₂ < v) (hj : j < u)
    (hsum : (u * i₁ + j₁ * v) + (u * i₂ + j₂ * v) = u * i + j * v) :
    i₁ + i₂ = i ∧ j₁ + j₂ = j := by
  rcases two_types hcop hi hi₁ hi₂ hsum with hA | hB
  · exact hA
  · omega

/-- **The congruence step in the proof of Lemma 2.2** (rows `0..u`):
if `j ≤ u`, then either type (A) holds, or `j = u`, both summands lie in
row `0`, and their columns add up to `i + v`. -/
theorem two_types_of_le {u v i j i₁ i₂ j₁ j₂ : Nat}
    (hcop : Nat.Coprime u v)
    (hi : i < v) (hi₁ : i₁ < v) (hi₂ : i₂ < v) (hj : j ≤ u)
    (hsum : (u * i₁ + j₁ * v) + (u * i₂ + j₂ * v) = u * i + j * v) :
    (i₁ + i₂ = i ∧ j₁ + j₂ = j) ∨
    (j = u ∧ j₁ = 0 ∧ j₂ = 0 ∧ i₁ + i₂ = i + v) := by
  rcases two_types hcop hi hi₁ hi₂ hsum with hA | ⟨hB1, hB2, _⟩
  · exact Or.inl hA
  · exact Or.inr ⟨by omega, by omega, by omega, hB1⟩

/-- **A corollary** (the note uses it after Lemma 2.2: both rows of a
representation of type (B) are at most `j - u`): in case (B) both
summands lie in rows at most `j - u`, and both columns exceed `i`. (Here
`j - u` is truncated subtraction on `Nat`; it is exact, as `j = j₁ + j₂ + u`.) -/
theorem typeB_bounds {u v i j i₁ i₂ j₁ j₂ : Nat}
    (hi₁ : i₁ < v) (hi₂ : i₂ < v)
    (hB : i₁ + i₂ = i + v ∧ j₁ + j₂ + u = j) :
    j₁ ≤ j - u ∧ j₂ ≤ j - u ∧ i + 1 ≤ i₁ ∧ i + 1 ≤ i₂ := by
  omega

/-- **An earlier wording of Lemma 2.1, transcribed**, under hypotheses that
the note's Lemma 2.1 does not have: `u ≥ 3` odd, `v > u` even and `j ≥ u + 1`
(`T` stands for the set of terms of `U(u, v)`). The general statement, for
every `j ≥ 0` and either order of `u` and `v`, is `two_types` above.
The hypotheses marked with a leading underscore are not used by the proof:
the statement holds for an arbitrary set `T` of natural numbers, without
distinctness of `x` and `y`, and without the bounds on `u`, `v`, `j`. -/
theorem lem_split_paper (u v : Nat) (T : Nat → Prop)
    (_hu3 : 3 ≤ u) (_hu_odd : u % 2 = 1) (_huv : u < v) (_hv_even : v % 2 = 0)
    (hcop : Nat.gcd u v = 1)
    (i j : Nat) (hi : i < v) (_hj : u + 1 ≤ j)
    (x y i₁ i₂ j₁ j₂ : Nat) (_hxT : T x) (_hyT : T y) (_hxy : x ≠ y)
    (hi₁ : i₁ < v) (hi₂ : i₂ < v)
    (hx : x = u * i₁ + j₁ * v) (hy : y = u * i₂ + j₂ * v)
    (hxy : x + y = u * i + j * v) :
    (i₁ + i₂ = i ∧ j₁ + j₂ = j) ∨
    (i₁ + i₂ = i + v ∧ j₁ + j₂ = j - u ∧ i ≤ v - 2) := by
  subst hx hy
  rcases two_types hcop hi hi₁ hi₂ hxy with hA | ⟨hB1, hB2, hB3⟩
  · exact Or.inl hA
  · exact Or.inr ⟨hB1, by omega, by omega⟩

end TwoTypes

-- Axiom audit (printed during `lake build`).
#print axioms TwoTypes.two_types
#print axioms TwoTypes.two_types_of_lt
#print axioms TwoTypes.two_types_of_le
#print axioms TwoTypes.typeB_bounds
#print axioms TwoTypes.lem_split_paper
