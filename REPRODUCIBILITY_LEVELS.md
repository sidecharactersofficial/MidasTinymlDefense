# Reproducibility Levels

Not every result in this artifact has the same reproducibility guarantee.
This document classifies results into four levels so reviewers can
understand what to expect.

## Level Definitions

| Level | Meaning | Examples in this artifact |
|-------|---------|---------------------------|
| R1 | Exact byte-identical reproduction | Rust unit tests (47 deterministic tests), cross-language validation, MCU DWT captures, routing gate accuracy |
| R2 | Deterministic numerical reproduction | INT8 specialist accuracy (quantized inference), SRAM/flash sizes, cycle counts |
| R3 | Statistical / tolerance-based reproduction | Defense-success rates (random-start PGD), gate verdicts near threshold, baseline battery |
| R4 | Verification using archived canonical outputs | On-device DWT captures (require hardware), Pi latency measurements |

## R1: Exact Byte-Identical

These results are deterministic given identical inputs. Verification
requires only checking that the output matches the archive.

- `cargo test --all` — 47 unit tests: momentum, penetration, rotation, phase boundary, budget gating, ring buffer, PCA-2 basis, CSV loading
- `results/ffi_validation_float32.json` — PyTorch vs TFLite FFI max |Δp| = 1.9e-6
- `results/ffi_validation_fp16.json` — max |Δp| = 1.9e-3
- `mcu/features/routing_gate_report.json` — deterministic logistic gate, accuracy 0.8766
- `mcu/features/specialists_cross_eval.json` — deterministic quantized inference

## R2: Deterministic Numerical

These results are numerically stable across runs but may have minor
formatting differences. Verification requires exact numerical comparison.

- INT8 specialist same-source accuracy (NSL 0.9091, UNSW 0.8578)
- MCU firmware: flash 60.9 KB, SRAM 18.7 KB (linker map)
- DWT cycle counts: T_sense 4705, T_theta 284, T_gate 117, T_rotate 839, T_inf 16320
- Gamma recalibration: NSL 0.970, UNSW 0.613 (deterministic P95 computation)

## R3: Statistical / Tolerance-Based

These results depend on stochastic optimization (random-start PGD, C&W).
Exact reproduction is impossible; tolerance-based comparison is used.

| Experiment | Tolerance | Notes |
|------------|-----------|-------|
| Defense-success rates (PGD, n=200) | ±0.02–0.05 absolute | Random-start PGD variance |
| Gate verdict (NSL, N=800) | Gap/SE stable ≥9 | Well above threshold |
| Gate verdict (UNSW, N=800) | Gap/SE ≤0.75 | Near threshold, noise-sensitive |
| Baseline battery (n=100) | ±0.03 absolute | Smaller sample size |
| W ablation gate verdicts | ±0.05 at N=200 | UNSW oscillates near threshold |

## R4: Archival Verification

These outputs are generated on specific hardware and should be verified by
inspecting the archived artifacts.

- `mcu/results/fw_ondevice_defense_pipeline_*.json` — DWT capture from DISCO-F407VG
- `results/hardware/` — Logic-analyzer cross-checks
- `results/pi/` — Raspberry Pi 5 on-device results (SLA load test, phase latency)
- `mcu/fw/build/mcu_fw.map` — Linker map for flash/SRAM accounting

## Implications for Reviewers

- Do not assume R3 results are deterministic. Defense-success rates will vary
  by ±0.02–0.05 on repeated runs.
- R1 and R2 results can be verified with `cargo test` and result file inspection.
- R4 verification requires trusting the archived hardware captures; the DWT
  counter cross-checks (DWT↔SysTick, Saleae Logic 8) provide independent
  validation of the measurement apparatus.
