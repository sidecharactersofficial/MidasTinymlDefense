# Expected Outputs

This document describes what happens when you run each major experiment.
Use this to verify that your environment is correctly configured.

## Rust Unit Tests

```bash
cargo test --all
```

**Expected runtime**: ~5 s

**Expected output**:
```
test result: ok. 47 passed; 0 failed; 0 ignored
```

**Expected properties**:
- All 47 tests pass deterministically
- Tests cover: momentum, penetration epsilon (orthogonal / anti-aligned /
  zero-norm), Givens rotation, phase boundary, budget-gated fallback,
  ring-buffer eviction, PCA-2 basis reconstruction, CSV loading

## Edge Pipeline (MockModel)

```bash
EDGE_CONFIG=configs/edge_config.json cargo run --bin edge
```

**Expected runtime**: ~2 s

**Expected output**:
- Pipeline startup log showing config validation
- 200 synthetic samples processed
- Per-frame defense metrics (epsilon_p, delta_theta, phase, latency)
- Clean exit

**Expected properties**:
- No panics or channel errors
- All 200 frames complete within the 50 ms SLA budget

## Attack Harness

```bash
cargo run --bin edge -- harness
```

**Expected runtime**: ~10 s

**Expected output**:
- `results/defense_success_rate.csv`
- `results/defense_success_rate.json`
- `results/latency_distribution.csv`
- `results/latency_distribution.json`
- `results/defense_rate_vs_pgd.csv`
- `results/defense_rate_vs_pgd.json`

**Expected properties**:
- CSV/JSON shaped for LaTeX table insertion
- Defense-success rates match paper Table rows

## Cross-Language Validation

```bash
cat results/ffi_validation_float32.json
```

**Expected properties**:
- `max_delta_p` ≤ 2.0e-6
- `label_flips` = 0
- Comparison: PyTorch vs Python TFLite interpreter vs Rust FFI

## MCU Host-Side Pipeline

### Feature Mapping (Steps 1–2)

```bash
python3 mcu/scripts/map_features.py
python3 mcu/scripts/unify_categoricals.py
python3 mcu/scripts/fit_unified_scaler.py
python3 mcu/scripts/downselect_dims.py
```

**Expected runtime**: ~5 min total

**Expected output**: Preprocessed features in shared 12-dim overlap space

### QAT Specialists (Step 3)

```bash
python3 mcu/scripts/qat_export_specialists.py
```

**Expected runtime**: ~10 min

**Expected output**: `models/mcu_specialist_nsl.tflite`, `models/mcu_specialist_unsw.tflite`

**Expected properties**: ~2,528 B each; INT8 quantized; d=12→16→1

### Gamma Recalibration (Step 4)

```bash
python3 mcu/scripts/recalibrate_gamma.py
```

**Expected runtime**: ~1 min

**Expected properties**:
- NSL gamma = 0.970 (benign P95)
- UNSW gamma = 0.613 (benign P95)

### Adaptive-Vulnerability Gate (Steps 5–6)

```bash
python3 mcu/scripts/adaptive_attacker_gate.py
python3 mcu/scripts/recheck_gate_n800.py
```

**Expected runtime**: ~30 min each

**Expected output**: `mcu/features/attacker_gate_report.json`

**Expected properties**:
- NSL coupled-basis gap: +0.153..+0.326, Gap/SE 9–15
- NSL fixed-basis gap: ≤0.045
- NSL verdict: **PASS**
- UNSW coupled-basis gap: ≤0.019 at N=800
- UNSW verdict: **NOT confirmed**

### Routing Gate (Step 7)

```bash
python3 mcu/scripts/train_routing_gate.py
```

**Expected runtime**: ~5 min

**Expected output**: `mcu/features/routing_gate_report.json`

**Expected properties**:
- Routing accuracy: 99.9988% (1/81,239 fallback)
- Routed deployment accuracy: 0.8766

### Cycle Model (Step 8)

```bash
python3 mcu/scripts/fw_cycle_model.py
```

**Expected runtime**: ~1 min

**Expected properties**: Per-stage cycle predictions matching DWT measurements
within ±5%.

## MCU Baseline Battery

```bash
python3 mcu/scripts/run_mcu_tier_baselines.py
```

**Expected runtime**: ~20 min

**Expected output**: `mcu/features/mcu_tier_baselines.json`

**Expected properties**:
- Undefended: 0.08 / 0.13 (NSL / UNSW)
- DACM: 0.06 / 0.04
- Chen: 0.44 / 0.30
- Smoothing: 0.0 / 0.0
- Adv-trained: 0.0 / 0.05

## W Ablation

```bash
python3 mcu/scripts/w_ablation.py
```

**Expected runtime**: ~30 min

**Expected output**: `mcu/features/w_ablation_report.json`

**Expected properties**: NSL gate passes at all W ∈ {2,3,4,6,8,10}

## Firmware Build

```bash
make -C mcu/fw
```

**Expected runtime**: ~10 s

**Expected output**: `mcu/fw/build/mcu_fw.{elf,bin,hex,map}`

**Expected properties**:
- Flash: 60.9 KB (5.9% of 1 MB)
- SRAM: 18.7 KB (9.7% of 192 KB)
