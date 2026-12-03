# Verification

This guide covers **fast verification** of the artifact without running
full reproduction experiments. Verification confirms that the provided files
support the paper's claims (*"A Goal, No Way: Stateful Fixed-Basis Moving-Target Defense for Bare-Metal to Gateway TinyML"*, IEEE EuroS&P Paper #38).
Reproduction (`REPRODUCE.md`) covers end-to-end regeneration.

## Prerequisites

```bash
# Edge tier (Rust)
rustup update stable    # requires Rust 1.85+

# Shadow/MCU tier (Python)
python3 -m venv .venv
. .venv/bin/activate
pip install torch numpy scipy

# Lean 4 formal verification (optional for theorem checks)
# Installed via elan: leanprover/lean4:v4.36.0
export PATH="$HOME/.elan/bin:$PATH"
```

## Fast One-Shot Verification

To verify the entire artifact in one command:

```bash
make verify
```

This automatically executes:
1. All 47 Rust unit and integration tests (`cargo test --all`)
2. File presence and structural validation of all experimental JSON outputs
3. Full 5-module mathematical audit suite (`python3 leanproofs/verify_math.py`)
4. Lean 4 formal machine-checked proofs (`lake build` & `midas_proofs`)

---

## Step-by-Step Manual Verification

### Step 1: Run Rust Tests

Confirm that the Edge-tier defense math and pipeline pass all 47 unit tests:

```bash
cargo test --all
```

Expected output: `test result: ok. 47 passed; 0 failed`

Tests cover: momentum, penetration epsilon (orthogonal / anti-aligned /
zero-norm), Givens rotation, phase boundary, budget-gated fallback,
ring-buffer eviction, PCA-2 basis reconstruction, CSV loading.

### Step 2: Run Edge Pipeline Smoke Test

Confirm the three-thread pipeline runs end-to-end with MockModel:

```bash
EDGE_CONFIG=configs/edge_config.json cargo run --bin edge
```

Expected: Pipeline processes 200 synthetic samples, prints per-frame defense
metrics, exits cleanly within SLA.

### Step 3: Run Lean 4 Machine-Checked Formal Verification

Confirm that every theoretical formulation, bound, and invariant is formally verified:

```bash
make verify-lean
make verify-math
```

Expected:
- `leanproofs`: 100% PASS with 0 `sorry`s and 0 axioms (Lemma 1, Lemma 2, Prop 1, Prop 2, SLAs)
- `verify_math.py`: 100% PASS across 200,000 Monte Carlo samples on $\mathbb{S}^{11}$ and $\mathbb{S}^{41}$

### Step 4: Inspect Cross-Language Validation

Verify that the shipped FFI validation results confirm cross-language fidelity:

```bash
cat results/ffi_validation_float32.json
cat results/ffi_validation_fp16.json
cat results/ffi_validation_int8.json
```

Expected properties:
- float32: max |Δp| ≤ 2.0e-6, zero label flips
- fp16: max |Δp| ≤ 2.0e-3, zero label flips
- int8: max |Δp| ≤ 2.0e-3, zero label flips

### Step 5: Inspect MCU Gate Reports

Verify that the adaptive-vulnerability gate results are present and consistent:

```bash
# Gate verdict (N=200 + N=800 recheck)
cat mcu/features/attacker_gate_report.json | python3 -m json.tool | head -40

# Routing gate report
cat mcu/features/routing_gate_report.json | python3 -m json.tool | head -20

# Baseline battery
cat mcu/features/mcu_tier_baselines.json | python3 -m json.tool | head -30

# Specialist cross-eval
cat mcu/features/specialists_cross_eval.json | python3 -m json.tool
```

Expected properties:
- NSL gate: Gap/SE ≥ 9 (coupled basis), Gap/SE ≤ 1.33 (fixed basis) → **PASS**
- UNSW gate: Gap/SE ≤ 0.75 → **NOT confirmed**
- Routing accuracy: 0.8766
- Cross-source specialist collapse: NSL→UNSW 0.3436, UNSW→NSL 0.5213

### Step 6: Inspect MCU Latency and Memory Artifacts

```bash
ls results/hardware/
cat mcu/results/fw_ondevice_defense_pipeline_*.json | python3 -m json.tool
```

Expected:
- Hardware DWT full defense path (`cosf`/`sinf`, STM32F407 @ 168.56 MHz): **0.1321 ms** (22,265.7 mean cycles, 1.321% of 10 ms SLA)
- Memory (`sram_flash_reconciliation.json`): Algorithmic MIDAS+gate ($d=12$) = 1,701 B (1.66 KiB); Production (`-DPROD_ONLY`) = 18,128 B SRAM (17.70 KiB, 9.22% of 192 KiB) & 61,032 B flash load image (59.60 KiB, 5.82% of 1 MiB)

### Step 7: Verify W Ablation and Gradient Alignment

```bash
cat mcu/features/w_ablation_report.json | python3 -m json.tool | head -30
cat mcu/features/grad_query_alignment.json | python3 -m json.tool | head -20
```

Expected properties:
- W ablation: NSL gate passes at all W ∈ {2,3,4,6,8,10}
- Gradient alignment: UNSW 0.692 > NSL 0.279 (refutes the geometric hypothesis)

## What Not to Expect

- **Exact byte-identical reproduction** for stochastic attacks (random-start
  PGD). Use tolerance-based comparison for defense-success rates.
- **Full MCU firmware build** without the ARM GCC cross-compiler and a
  DISCO-F407VG board. Pre-compiled binaries and linker maps are provided.
- **TFLite FFI runs** without the vendored TFLite prebuilts for your platform.
  Verify with `--features tflite` only if your architecture is x86_64 or aarch64.
