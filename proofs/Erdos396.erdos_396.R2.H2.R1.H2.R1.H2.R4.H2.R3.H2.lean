import OMAReductions.R_Erdos396_erdos_396_R2_H2_R1_H2_R1_H2_R4_H2_R3

-- Credit: @BerndAureliusBelmont
-- Write m = p ^ j and q = m * a + r with r < m. If 2 * r < m, then (2 * q) / m = 2 * a,
-- contradicting 2 * (q / m) < (2 * q) / m. Hence m ≤ 2 * r.

theorem OMA.solution : OMA.R_Erdos396_erdos_396_R2_H2_R1_H2_R1_H2_R4_H2_R3.H2 := by
  intro p q j hp _ hlt
  have hm : 0 < p ^ j := pow_pos hp.pos j
  by_contra hcon
  push_neg at hcon
  have hq : 2 * q = 2 * (q % p ^ j) + p ^ j * (2 * (q / p ^ j)) := by
    calc 2 * q = 2 * (q % p ^ j + p ^ j * (q / p ^ j)) := by rw [Nat.mod_add_div]
      _ = 2 * (q % p ^ j) + p ^ j * (2 * (q / p ^ j)) := by ring
  have hdiv : (2 * q) / p ^ j = 2 * (q / p ^ j) := by
    rw [hq, Nat.add_mul_div_left _ _ hm, Nat.div_eq_of_lt hcon, zero_add]
  omega
