# Scientific Claim Map

Stable identifiers for every scientific claim in the artifact. Each entry
links a paper claim to its evidence, generating script, and output file.

| ID | Paper Claim | Evidence | Script / Code | Output |
|---|---|---|---|---|
| C1 | Routed INT8 deployment accuracy 0.8766 via 21-B logistic gate | Routing gate routes 99.9988% correctly (1/81,239 fallback); routed accuracy equals oracle-provenance | `mcu/scripts/train_routing_gate.py` | `mcu/features/routing_gate_report.json` |
| C2 | On-device defense latency 0.1321 ms/frame (1.321% of 10 ms SLA) | DWT-timestamped 50-frame firmware capture on STM32F407 @ 168.56 MHz (22,265.7 mean cyc using newlib `cosf`/`sinf`; 1,685,600 cyc SLA) | `mcu/fw/src/main.cc`, `mcu/scripts/parse_defense_capture.py` | `mcu/results/fw_ondevice_defense_pipeline_*.json` |
| C3 | Memory footprint 59.60 KiB flash / 17.70 KiB SRAM (`-DPROD_ONLY`) on STM32F407 | Linker map reconciliation: 18,128 B SRAM (9.22% of 192 KiB), 61,032 B flash load image (5.82% of 1 MiB); algorithmic MIDAS+gate state 1,701 B (1.66 KiB); benchmark build 19,184 B SRAM / 62,816 B flash | `mcu/fw/Makefile`, `mcu/scripts/sram_reconciliation.py` | `mcu/features/sram_flash_reconciliation.json` |
| C4 | Adaptive-vulnerability gate: NSL PASS (Gap/SE 9–15), UNSW not confirmed (Gap/SE ≤0.75) | N=200 gate then N=800 recheck under `|gap|>0.02 AND gap/SE>1.0` rule | `mcu/scripts/adaptive_attacker_gate.py`, `mcu/scripts/recheck_gate_n800.py` | `mcu/features/attacker_gate_report.json` |
| C5 | Baseline battery ordering: Chen strongest on PGD (0.44/0.30), DACM cheaply defeated (0.06/0.04) | Per-source INT8 specialist evaluation, n=100/source | `mcu/scripts/run_mcu_tier_baselines.py` | `mcu/features/mcu_tier_baselines.json` |
| C6 | W ablation: gate is window-size invariant (NSL passes at all W ∈ {2,3,4,6,8,10}) | Same-sample ring-buffer sweep, both basis configurations | `mcu/scripts/w_ablation.py` | `mcu/features/w_ablation_report.json` |
| C7 | Cross-language validation max |Δp| = 1.9e-6 (float32), zero label flips | PyTorch vs Python TFLite interpreter vs Rust FFI comparison | `shadow/export_surrogate_to_tflite.py`, `edge/src/tflite_ffi.rs` | `results/ffi_validation_*.json` |
| C8 | Budget-gated fallback guarantees real-time delivery (0 SLA violations in 50k queries) | SLA load test on Raspberry Pi 5, p99 = 0.0021 ms | `edge/src/` (budget-gating logic), `tools/run_sla_pi.sh` | `results/pi/sla_load_test.json` |
| C9 | Gradient-to-query alignment does NOT explain UNSW non-confirmation | UNSW shows more gradient energy in coupled subspace (0.692 vs NSL 0.279) — opposite of prediction | `mcu/scripts/grad_query_alignment.py` | `mcu/features/grad_query_alignment.json` |
| C10 | INT8 specialist cross-source collapse (0.34 / 0.52) motivates routing | Per-source accuracy vs cross-source evaluation | `mcu/scripts/eval_specialists_cross.py` | `mcu/features/specialists_cross_eval.json` |
| C11 | Machine-checked formal verification in Lean 4 (0 sorrys, 0 axioms) | Machine-checked Lean 4 package verifying Lemma 1, Lemma 2, Proposition 1, Proposition 2, and Hardware SLA Invariants | `leanproofs/lakefile.toml`, `leanproofs/MidasProofs/Basic.lean` | `leanproofs/MATH_AUDIT_REPORT.md` |
| C12 | Edge gateway throughput >276,000 QPS with sub-2 μs latency | Multi-threaded 3-stage Rust pipeline (K=4 bounded crossbeam queues) sustaining 276,400 QPS (p50: 0.0014 ms, p99: 0.0021 ms, 0 SLA violations) | `edge/src/`, `tools/run_sla_pi.sh` | `results/pi/sla_load_test.json` |

## Claim Dependencies

```
C10 (cross-source collapse)
    └── motivates C1 (routing gate)
        └── enables on-device deployment
            ├── measured by C2 (latency: 0.1321 ms, 22,266 cyc)
            ├── measured by C3 (memory: 59.60 KiB flash / 17.70 KiB SRAM -DPROD_ONLY)
            └── validated by C4 (gate)
                ├── boundary tested by C6 (W ablation)
                └── open question explored by C9 (alignment)
C5 (baselines) independently validates C4
C7 (cross-language) validates the porting fidelity
C8 (SLA) & C12 (throughput) validate the edge pipeline
C11 (Lean 4) formally machine-checks all theoretical foundations
```

## Cross-References

- **Paper Title**: *A Goal, No Way: Systems Feasibility and Adaptive-Robustness Limits of Stateful Fixed-Basis Moving-Target Defense in Embedded Machine Learning*
- **Defense math**: `docs/ARCHITECTURE.md`
- **Formal Verification**: `leanproofs/README.md`
- **ADRs**: `docs/adr/` (0001–0006)
- **Postmortems**: `docs/postmortems/`
- **Provenance**: `PROVENANCE.md`
- **Limitations**: `LIMITATIONS.md`
