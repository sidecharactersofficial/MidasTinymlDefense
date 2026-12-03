# Reviewer Verification Checklist

Use this checklist to verify the artifact systematically. Each section maps
to a claim or reproducibility requirement from the paper:
*"A Goal, No Way: Systems Feasibility and Adaptive-Robustness Limits of Stateful Fixed-Basis Moving-Target Defense in Embedded Machine Learning"*.

## Environment Setup
- [ ] Rust 1.85+ installed (`rustup update stable`)
- [ ] Python 3.10+ with PyTorch, NumPy, SciPy
- [ ] `cargo test --all` passes (47 tests)
- [ ] Edge pipeline runs (`cargo run --bin edge`)
- [ ] Lean 4 toolchain `v4.36.0` installed (`elan`)

## Claim C1 — Routed deployment accuracy 0.8766
- [ ] `mcu/features/routing_gate_report.json` present
- [ ] Routing accuracy = 99.9988% (1/81,239 fallback)
- [ ] Routed accuracy = 0.8766
- [ ] `mcu/scripts/train_routing_gate.py` executes without error

## Claim C2 — On-device latency 0.1321 ms/frame (22,266 cycles)
- [ ] `mcu/results/fw_ondevice_defense_pipeline_*.json` present
- [ ] Full defense path (`cosf`/`sinf`, STM32F407 @ 168.56 MHz) = 22,265.7 mean cycles = 0.1321 ms (1.321% of 10 ms SLA)
- [ ] Per-stage breakdown: $T_{\text{sense}}=4{,}705.0$, $T_{\Delta\theta}=284.3$, $T_{\text{gate}}=117.0$, $T_{\text{rotate}}=839.1$, $T_{\text{inf}}=16{,}320.3$
- [ ] DWT counter cross-check documented in `docs/mcu-measurement-procedure.md` and Saleae Logic 8 hardware artifacts

## Claim C3 — Memory 59.60 KiB flash / 17.70 KiB SRAM (`-DPROD_ONLY`)
- [ ] `mcu/features/sram_flash_reconciliation.json` present
- [ ] `mcu/scripts/sram_reconciliation.py` reconciles SRAM/Flash accounting
- [ ] Algorithmic MIDAS state + gate ($d=12$) = 1,701 B (1,680 B ring/matrices/state + 21 B gate = 1.66 KiB)
- [ ] Production firmware (`-DPROD_ONLY`): 18,128 B SRAM (17.70 KiB, 9.22% of 192 KiB); 61,032 B flash load image (59.60 KiB, 5.82% of 1 MiB); `.rodata` Flash gate+basis+sigmoid LUT = 404 B
- [ ] Benchmark firmware (+1,050 B DWT arrays): 19,184 B SRAM / 62,816 B flash load image

## Claim C4 — Adaptive-vulnerability gate
- [ ] `mcu/features/attacker_gate_report.json` present
- [ ] NSL coupled-basis Gap/SE ≥ 9 → **PASS**
- [ ] NSL fixed-basis Gap/SE ≤ 1.33
- [ ] UNSW coupled-basis Gap/SE ≤ 0.75 → **NOT confirmed**
- [ ] N=800 recheck discipline applied

## Claim C5 — Baseline battery ordering
- [ ] `mcu/features/mcu_tier_baselines.json` present
- [ ] Chen query-blinding strongest: NSL 0.44 / UNSW 0.30
- [ ] DACM rotation: NSL 0.06 / UNSW 0.04
- [ ] Input-smoothing: 0.0 / 0.0
- [ ] Adversarial training: 0.0 / 0.05

## Claim C6 — W ablation invariance
- [ ] `mcu/features/w_ablation_report.json` present
- [ ] NSL gate passes at all W ∈ {2,3,4,6,8,10}
- [ ] UNSW verdict oscillates ±0.05 (noise, not W effect)

## Claim C7 — Cross-language validation
- [ ] `results/ffi_validation_float32.json` present
- [ ] max |Δp| ≤ 2.0e-6 (float32)
- [ ] Zero label flips
- [ ] `results/ffi_validation_fp16.json` — max |Δp| ≤ 2.0e-3

## Claim C8 — Budget-gated SLA guarantee
- [ ] `results/pi/sla_load_test.json` present
- [ ] 0 SLA violations in 50k queries
- [ ] p99 latency well below 50 ms budget
- [ ] Budget-gating logic in `edge/src/` (Instant-based deadline)

## Claim C9 — Gradient alignment refutation
- [ ] `mcu/features/grad_query_alignment.json` present
- [ ] UNSW alignment = 0.692 > NSL = 0.279
- [ ] Refutes geometric hypothesis for UNSW non-confirmation

## Claim C10 — Cross-source specialist collapse
- [ ] `mcu/features/specialists_cross_eval.json` present
- [ ] NSL→UNSW collapse = 0.3436
- [ ] UNSW→NSL collapse = 0.5213
- [ ] Same-source: NSL 0.9091, UNSW 0.8578

## Claim C11 — Machine-Checked Formal Proofs (Lean 4)
- [ ] `leanproofs/lakefile.toml` and `leanproofs/MidasProofs/Basic.lean` present
- [ ] `make verify-lean` succeeds (100% PASS, 0 sorry, 0 axioms)
- [ ] `make verify-math` passes all numerical & Monte Carlo checks on $\mathbb{S}^{11}$/$\mathbb{S}^{41}$
- [ ] Machine-checks Lemma 1, Lemma 2, Proposition 1, Proposition 2, and Hardware SLA Invariants

## Claim C12 — Edge Gateway Throughput and Scalability
- [ ] Multi-threaded Rust pipeline with bounded crossbeam queues ($K=4$)
- [ ] Pinned worker scalability: 1 worker 122.8k QPS, 2 workers 201.4k QPS, 4 workers 276.4k QPS
- [ ] Latency distribution: p50 = 0.0014 ms, p99 = 0.0021 ms, zero SLA violations
- [ ] Zero hot-path heap allocations (resident set size 24.8 MB)

## Provenance
- [ ] `PROVENANCE.md` documents Python → Rust → MCU evolution
- [ ] `docs/adr/` contains ADR-0001 through ADR-0006
- [ ] `docs/postmortems/` contains 5 hardware debugging records
- [ ] Canonical vs superseded configurations are clearly distinguished

## Limitations
- [ ] DACM rotation cheaply defeated — understood
- [ ] UNSW gate non-confirmation — understood
- [ ] MCU T_sense = compute only — understood
- [ ] C&W-L2 degenerate on INT8 — understood

## Artifact Integrity
- [ ] All result files present in `results/` and `mcu/features/`
- [ ] Canonical configs present: `configs/edge_config.json`, `configs/mcu_config.json`
- [ ] No author-identifying information in committed files
- [ ] Rust workspace builds cleanly (`cargo build --all`)
