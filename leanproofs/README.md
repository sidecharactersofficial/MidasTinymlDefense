# MIDAS: Formal Verification & Mathematical Audit in Lean 4

This directory contains the machine-checked formal verification in Lean 4 and the step-by-step mathematical soundness verification for all theoretical foundations, bounds, and complexity counts established in the **MIDAS** paper (*IEEE EuroS&P 2026*).

## Directory Structure

- `MATH_AUDIT_REPORT.md`: Comprehensive line-by-line mathematical audit report dissecting every lemma, proposition, and equation in `artifact/midas_revised.tex` and Appendix A.
- `verify_math.py`: Standalone executable Python mathematical verification test suite checking algebraic identities, SO(d) involution, Taylor curvature bounds, Beta coordinate moments, and hardware SLA invariants.
- `MidasProofs/Basic.lean`: Lean 4 formal proofs for all core mathematical theorems and propositions (0 `sorry`, verified with `omega`).
- `MidasProofs.lean`: Root library entry point for Lake.
- `Main.lean`: Executable driver reporting verification status.
- `lakefile.toml` / `lean-toolchain`: Lake project configuration (Lean v4.36.0).

---

## Verified Theorems and Formulations

| Paper Section | Label | Description | Lean Formalization | Status |
|:---|:---|:---|:---|:---:|
| **Section V & App. A.1** | `lem:rotation-bound` | **Lemma 1**: Projected Gradient Rotation under Fixed-Basis Projection | `lemma1_bracket_cancellation`<br>`lemma1_givens_inner_product`<br>`lemma1_orthogonal_complement_invariance`<br>`lemma1_curvature_bound_zero`<br>`lemma1_curvature_bound_monotone` | **PROVED** (0 `sorry`) |
| **Section V & App. A.4** | `lem:decoupling` | **Lemma 2**: Adaptive Attacker Gradient Decoupling under Fixed Basis | `lemma2_total_derivative_decomposition`<br>`lemma2_fixed_basis_derivative_zero`<br>`lemma2_dof_collapse_mcu`<br>`lemma2_dof_collapse_gateway`<br>`lemma2_negative_feedback_bound` | **PROVED** (0 `sorry`) |
| **Section V & App. A.2** | `prop:fpr` | **Proposition 1**: False Positive Rate under Isotropic Benign Baselines | `prop1_symmetry_implies_zero_mean`<br>`prop1_beta_moment_algebra`<br>`prop1_chernoff_exponent_scaled`<br>`prop1_chernoff_tail_strictly_negative`<br>`prop1_hoeffding_window_scaling` | **PROVED** (0 `sorry`) |
| **Section IX & App. A.3** | `prop:stateful` | **Proposition 2**: Formal Dynamics of Stateful Evasion Strategies | `prop2_dilution_cross_multiplied`<br>`prop2_dilution_at_least_half`<br>`prop2_query_inflation_strict`<br>`prop2_query_inflation_concrete`<br>`prop2_rotation_persists`<br>`prop2_slow_probe_budget_scaling`<br>`prop2_socket_partitioning_memory` | **PROVED** (0 `sorry`) |
| **Section VI & Tab. I, II** | `inv:sla` | **Systems Invariants**: Dual-Tier Real-Time Hardware SLAs | `mcu_sla_headroom_invariant`<br>`edge_sla_headroom_invariant`<br>`lut_interpolation_error_bound` | **PROVED** (0 `sorry`) |

---

## How to Run the Verification

### 1. Build and Run the Lean 4 Formal Proofs
```bash
export PATH="$HOME/.elan/bin:$PATH"
cd leanproofs
lake build
./.lake/build/bin/midas_proofs
```

### 2. Run Individual File Verification in Lean 4
```bash
export PATH="$HOME/.elan/bin:$PATH"
lean leanproofs/MidasProofs/Basic.lean
```

### 3. Run the Python Computational Verification Suite
```bash
python3 leanproofs/verify_math.py
```
