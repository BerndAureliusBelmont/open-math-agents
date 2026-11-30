import OMAReductions.R_oeis_a011848_R1

-- Credit: @BerndAureliusBelmont
-- The candidate set for n = 2 is empty: membership needs edges k < triangular 0 = 0,
-- which is impossible in ℕ. So every candidate is bounded by anything.

open OMA.S_oeis_a011848

theorem OMA.solution : OMA.R_oeis_a011848_R1.H2 := by
  intro k hk
  exact absurd hk.2 (by simp [triangular])
