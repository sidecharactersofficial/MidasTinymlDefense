# Reviewer Guide

This artifact accompanies the paper:
**"A Goal, No Way: Stateful Fixed-Basis Moving-Target Defense for Bare-Metal to Gateway TinyML"**
(IEEE EuroS&P Paper #38).

The repository implements **MIDAS** (Micro-Inference Defense with Adaptive State) across three mirrored implementation tiers (Rust, Python, C firmware) plus a self-contained Lean 4 formal machine-checked verification package. Reviewers do not need to inspect the repository linearly.

## Quick Navigation

| If you are reviewing... | Start here |
|---|---|
| Defense math (rotation, momentum, penetration) | `docs/ARCHITECTURE.md` |
| Formal machine-checked proofs (Lean 4) | `leanproofs/README.md` |
| Edge runtime (Rust three-thread pipeline) | `edge/src/` |
| Attack / Evaluation harness (Python) | `shadow/` (symlinked as `harness/`) |
| MCU INT8 deployment pipeline | `mcu/scripts/` |
| MCU firmware (TFLM, DWT measurement) | `mcu/fw/` |
| On-device measurement procedure | `docs/mcu-measurement-procedure.md` |
| Adaptive-vulnerability gate | `mcu/scripts/adaptive_attacker_gate.py` |
| Routing gate + specialist cross-eval | `mcu/scripts/train_routing_gate.py` |
| Architectural Decision Records | `docs/adr/` |
| Hardware postmortems (DWT, DMA, OpenOCD) | `docs/postmortems/` |
| Reproduce paper tables | `REPRODUCE.md` |
| Historical methodology changes | `PROVENANCE.md` |
| Known limitations | `LIMITATIONS.md` |
| Claim-to-evidence mapping | `CLAIM_MAP.md` |
| Review verification checklist | `REVIEW_CHECKLIST.md` |
| Fast verification | `VERIFY.md` |
| Full reproduction | `REPRODUCE.md` |

## Suggested Review Paths

### 15-minute scientific sanity check
1. `CLAIM_MAP.md` — understand the claim structure
2. `docs/ARCHITECTURE.md` — inspect defense math (momentum, penetration, rotation)
3. `VERIFY.md` — run `make verify` for end-to-end check (Rust + Lean 4 + Python)
4. `LIMITATIONS.md` — understand boundaries

### 30-minute methodology & formal proofs review
1. `leanproofs/README.md` — inspect machine-checked proofs (0 sorry, 0 axioms)
2. `docs/ARCHITECTURE.md` — defense pipeline, dual-phase rotation schedule
3. `docs/adr/0006-as-is-nsl-caveat-unsw-not-confirmed.md` — honest gate verdict
4. `mcu/scripts/adaptive_attacker_gate.py` — gate implementation
5. `mcu/scripts/recheck_gate_n800.py` — N=800 recheck
6. `shadow/run_attacks.py` — PGD/C&W attack harness

### 2-hour reproducibility review
1. `VERIFY.md` — Rust tests, result file inspection, smoke tests, Lean 4 build
2. `REPRODUCE.md` — full reproduction instructions for all three tiers
3. Run `cargo test --all` for Edge tier verification
4. Run `make verify-lean` and `make verify-math` for theory verification
5. Inspect `results/` and `mcu/features/` for archived experimental data
6. `EXPECTED_OUTPUTS.md` — verify outputs match expectations

### 30-minute provenance review
1. `PROVENANCE.md` — methodological evolution (Python → Rust → MCU)
2. `docs/adr/` — decision rationale (ADR-0001 through ADR-0006)
3. `docs/postmortems/` — hardware debugging trail
4. Compare shadow (Python) and edge (Rust) implementations

## Architecture Overview

| Tier | Tech | Code | Target & Constraints |
|------|------|------|----------------------|
| **Theory** | Lean 4 `v4.36.0` | `leanproofs/` | Machine-checked proofs (Lemma 1, Lemma 2, Prop 1, Prop 2, SLAs) |
| **Edge** | Rust 1.85+ | `edge/`, `core/` | 3-thread pipeline, >276k QPS, p50=0.0014 ms, SLA=50 ms (Pi 5 / x86_64) |
| **Shadow / Harness** | Python / PyTorch | `shadow/` (`harness/`) | Surrogate, differentiable backprop, PGD/C&W attacks, TFLite export |
| **MCU** | Bare-metal C (TFLM) | `mcu/fw/`, `mcu/scripts/` | 22,266 cyc (0.1321 ms, 1.321% SLA), 1.66 KiB state, 17.70 KiB SRAM (`-DPROD_ONLY`, STM32F407) |

## Dataset Caveats

- **NSL-KDD** features are loaded from CSV at runtime. The shadow tier trains
  and exports the surrogate model from this data.
- **UNSW-NB15** features are pre-mapped to a shared 12-dim overlap space for
  the MCU tier. The MCU scripts implement the full preprocessing pipeline.
- Reviewers with limited time can verify all claims using the shipped results
  and model checkpoints without re-running data pipelines or attack harnesses.
