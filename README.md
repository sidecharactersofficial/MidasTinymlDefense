<div align="center">

# Reproducibility Artifact

**A Goal, No Way: Stateful Fixed-Basis Moving-Target Defense for Bare-Metal to Gateway TinyML**  
*Under submission to IEEE European Symposium on Security and Privacy (EuroS&P 2027) — Paper #38*

[![Rust](https://img.shields.io/badge/rust-1.85+-E95522?style=flat-square&logo=rust&logoColor=white)](https://www.rust-lang.org)
[![Python](https://img.shields.io/badge/python-3670A0?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Lean 4](https://img.shields.io/badge/lean_4-v4.36.0-blue?style=flat-square&logo=lean&logoColor=white)](https://lean-lang.org)
[![Status](https://img.shields.io/badge/status-research-purple?style=flat-square)]()

</div>

---

Everything needed to reproduce every table, figure, and machine-checked formal proof of the paper from the shipped checkpoints, scripts, result files, Lean 4 packages, and firmware.

## Artifact Navigation

```
                    ARTIFACT NAVIGATION
                          │
          ┌───────────────┼────────────────┐
          │               │                │
       CLAIMS          EVALUATION       PROVENANCE
          │               │                │
     CLAIM_MAP.md     Edge tier        ADRs 0001–0006
          │           Shadow tier      postmortems
          │           MCU tier         superseded
          │           Lean 4 proofs
     Paper Sections
          │
      Evidence
```

| If you are reviewing... | Start here |
|---|---|
| Defense math (rotation, momentum, penetration) | `docs/ARCHITECTURE.md` |
| Machine-checked formal proofs (Lean 4) | `leanproofs/README.md` |
| Edge runtime (Rust three-thread pipeline) | `edge/src/` |
| Attack / Evaluation harness (Python) | `shadow/` (symlinked as `harness/`) |
| MCU INT8 deployment pipeline | `mcu/scripts/` |
| MCU firmware (TFLM, DWT measurement) | `mcu/fw/` |
| On-device measurement procedure | `docs/mcu-measurement-procedure.md` |
| Adaptive-vulnerability gate (N=800 recheck) | `mcu/scripts/recheck_gate_n800.py` |
| Routing gate + specialist cross-eval | `mcu/scripts/train_routing_gate.py` |
| Architectural Decision Records | `docs/adr/` |
| Hardware postmortems | `docs/postmortems/` |
| Review verification checklist | `REVIEW_CHECKLIST.md` |
| Reproduce paper tables | `REPRODUCE.md` |
| Historical methodology changes | `PROVENANCE.md` |
| Known limitations | `LIMITATIONS.md` |
| Claim-to-evidence mapping | `CLAIM_MAP.md` |
| Fast verification | `VERIFY.md` |

```
.
├── README.md                     Overview and quick start
├── REVIEWER_GUIDE.md             Entry point for reviewers
├── REVIEW_CHECKLIST.md           Bounded verification checklist
├── CLAIM_MAP.md                  Scientific claim → evidence navigation
├── VERIFY.md                     Fast verification without full reproduction
├── REPRODUCE.md                  Full reproduction instructions
├── run_benchmarks.sh             Automated benchmark reproduction script
├── LIMITATIONS.md                Explicit boundaries of the artifact
├── PROVENANCE.md                 Methodological history and superseded code
├── REPRODUCIBILITY_LEVELS.md     Classification of reproduction guarantees
├── EXPECTED_OUTPUTS.md           What to expect when running each experiment
├── CITATION_TO_ARTIFACT.md       Versioning and citation information
├── Makefile                      Verification & reproduction pipeline
├── Cargo.toml                    Rust workspace (edge, edge-core)
├── configs/                      Hyperparameter configs (Edge + MCU)
│   ├── edge_config.json          Edge tier: W=10, D=42, γ=2.3061
│   └── mcu_config.json           MCU tier: W=10, D=12, per-source γ
├── core/                         edge-core library (ring buffer, math, rotation)
├── edge/                         Edge tier Rust runtime
│   ├── src/                      Three-thread pipeline, InferenceModel trait
│   ├── tests/                    47 unit tests
│   └── vendor/                   TFLite prebuilts (x86_64, aarch64)
├── leanproofs/                   Lean 4 Formal Verification Package
│   ├── lakefile.toml             Lake build configuration
│   ├── lean-toolchain            leanprover/lean4:v4.36.0
│   ├── MidasProofs/Basic.lean    Machine-checked proofs (0 sorry, 0 axioms)
│   ├── Main.lean                 CLI test runner
│   ├── verify_math.py            200k-sample Monte Carlo test suite
│   └── MATH_AUDIT_REPORT.md      Line-by-line mathematical audit
├── shadow/                       Shadow / Attack Harness tier (symlinked: harness/)
│   ├── defense.py                Python defense implementation
│   ├── attacks.py                PGD, FGSM implementations
│   ├── cw_attack.py              Carlini–Wagner L2 attack
│   ├── run_attacks.py            Naive/adaptive PGD + C&W harness
│   ├── run_attacks_tflite.py     Production-classifier attack battery
│   ├── export_surrogate_to_tflite.py  TFLite model export
│   └── ...                       Diagnostics, gradient checks, baselines
├── mcu/                          MCU tier
│   ├── scripts/                  Host-side pipeline (8 ordered steps)
│   ├── fw/                       Bare-metal TFLM firmware (DISCO-F407VG)
│   ├── features/                 Gate reports, specialist eval, baselines
│   └── results/                  Timestamped experimental captures
├── models/                       Trained checkpoints and TFLite models
├── results/                      Archived experimental outputs
│   ├── hardware/                 DWT captures, logic-analyzer cross-checks
│   └── pi/                       Raspberry Pi 5 on-device results
├── tools/                        Deployment scripts (Pi SSH, flash)
└── docs/
    ├── ARCHITECTURE.md           Edge runtime: pipeline, threads, defense math
    ├── mcu-measurement-procedure.md  Reproducible SWD recipe
    ├── adr/                      ADRs 0001–0006
    └── postmortems/              DWT base bug, DMA bug, NDTR, code-sinking, OpenOCD
```

## Results Summary (Matching Published Paper)

| Metric | Baseline | This Work (MIDAS) | Published Paper Reference |
|---|---|---|---|
| **Routed deployment accuracy** | Merged classifier collapses cross-source (0.34 / 0.52) | **0.8766** | 21-B logistic gate; 99.9988% routing (1/81,239 fallback); Section 7.2 |
| **On-device defense latency** | 10 ms real-time SLA | **0.1321 ms / frame (22,265.7 cyc)** | 1.321% of 10 ms MCU SLA (`cosf`/`sinf` on STM32F407 @ 168.56 MHz); Table 3 |
| **On-device memory footprint** | 192 KiB SRAM / 1 MiB Flash | **17.70 KiB SRAM (18,128 B) / 59.60 KiB Flash (61,032 B)** | `-DPROD_ONLY` linker reconciliation; algorithmic MIDAS+gate $d=12$ is 1,701 B (1.66 KiB); Table 2 |
| **Edge Gateway throughput** | 50 ms SLA | **276,233 QPS (lower bound)** | Raspberry Pi 5; p50 = 0.0014 ms, p99 = 0.0021 ms, 0 SLA violations; Table 4 |
| **Formal verification** | Pen-and-paper derivations | **100% Machine-Checked (Lean 4)** | 23 theorems, 0 sorrys; Lemma 1, Lemma 2, Prop 1, Prop 2, Hardware SLAs; Appendix A |
| **PGD defense-success (MCU)** | Undefended 0.08 (NSL) / 0.13 (UNSW) | **Fixed PCA-2: 0.06 (NSL) / 0.04 adapt (UNSW)** | Zero PGD gain over undefended; Chen 0.44 / 0.30 (black-box reject); Table 9 |
| **Fixed basis adaptive stability** | Coupled basis leaks: naive 0.480 $\to$ adapt 0.060 | **Fixed PCA-2: 0.080 $\to$ 0.075 (EOT-8: 0.045)** | Eliminates adaptive gap, exposes zero net PGD hardening vs undefended 0.145; Tables 6–7 |
| **Surrogate-to-production transfer** | Adversarial training transfers at 0.380 ASR | **Coupled PGD: 0.270 ASR / 20-rest BPDA: 0.220 ASR** | Surrogate 20-restart fixed BPDA fails (0.005 DS) yet transfers less across models; Table 7 |
| **Clean accuracy gating** | Unconditional below-$\gamma$ rotation hurts acc | **Gated $\Delta\theta{=}0$: 86.86% ($+1.45$ pp)** | Unclamped 45.07% / clamped 54.07% vs unrotated 85.42% ($n=82,323$); Table 5 |
| **Adaptive-vulnerability gate** | — | NSL **PASS** (Gap/SE 9–15) · UNSW **not confirmed** ($\le 0.75$) | Honest negative-control reporting, ADR-0006; Table 8 |

## Quick start

```bash
# Fast verification of tests, results, math suite, and Lean 4 proofs
make verify

# Edge tier: three-thread pipeline with MockModel (200 synthetic samples)
EDGE_CONFIG=configs/edge_config.json cargo run --bin edge

# TFLite production classifier (falls back to MockModel on load failure)
EDGE_MODEL_PATH=models/classifier_fp16.tflite \
    cargo run --release --features tflite --bin edge

# Generate LaTeX-ready report tables (CSV + JSON)
cargo run --bin edge -- harness

# MCU tier: firmware build + flash (DISCO-F407VG over SWD)
make -C mcu/fw
st-flash write mcu/fw/build/mcu_fw.bin 0x08000000
```

## Architecture

```mermaid
graph LR
    subgraph S["Core 0"]
        ST["Sensor Thread"]
        SS["SensorSource<br/>(trait)"]
        ST --- SS
    end
    subgraph D["Core 1"]
        DT["Defense Thread"]
        RB["Ring Buffer"]
        DT --- RB
    end
    subgraph R["Core 2"]
        RT["Rotation Thread"]
        M["InferenceModel<br/>(trait)"]
        RT --- M
    end

    ST -- "bounded channel<br/>feature vectors" --> DT
    DT -- "bounded channel<br/>DefenseCommand" --> RT

    style S fill:#1a1a2e,stroke:#e94560,color:#eee
    style D fill:#16213e,stroke:#0f3460,color:#eee
    style R fill:#0f3460,stroke:#e94560,color:#eee
    style ST fill:#1a1a2e,stroke:#e94560,color:#eee
    style DT fill:#16213e,stroke:#0f3460,color:#eee
    style RT fill:#0f3460,stroke:#e94560,color:#eee
    style SS fill:#1a1a2e,stroke:#e94560,color:#eee
    style RB fill:#16213e,stroke:#0f3460,color:#eee
    style M fill:#0f3460,stroke:#e94560,color:#eee
```

- **Core 0** — receives feature vectors (TCP/UART behind a trait, swappable for real hardware).
- **Core 1** — owns the ring buffer; computes cosine momentum $M_t = \cos(v_t, v_{t-1})$ and Penetration Epsilon $\varepsilon_p = \frac{1}{W} \sum_{i=1}^W \|v_i\|_2 \max(0, M_i)$, then decides the rotation angle.
- **Core 2** — applies the **budget-gated** Givens rotation and runs inference through the `InferenceModel` trait; records latency.
- **Core 3** — reserved (unpinned).

The defense uses a **dual-phase rotation schedule**:

| Phase | Condition | Rotation angle |
|-------|-----------|----------------|
| **Archimedean** | $\varepsilon_p \le \gamma$ | $\Delta\theta = \lambda \varepsilon_p$ |
| **Logarithmic** | $\varepsilon_p > \gamma$ | $\Delta\theta = \min(\lambda \exp(k (\varepsilon_p - \gamma)), \Delta\theta_{\max})$ |

Full runtime design and defense math: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Repository tiers

Four **mirrored tiers** — formal theory, host-side analysis, edge gateway, and embedded firmware stay in lockstep:

| Tier | Tech | Code | Target & Purpose |
|------|------|------|------------------|
| **Formal Proofs** | Lean 4 `v4.36.0` | [`leanproofs/`](./leanproofs) | Formal machine-checked proofs of all lemmas, propositions, and SLAs (0 sorry) |
| **Edge Gateway** | Rust (`1.85+`) | [`edge/`](./edge), [`core/`](./core) | 3-thread pipeline, bounded queues, >276k QPS on Raspberry Pi 5 / x86_64 |
| **Shadow / Harness** | Python / PyTorch | [`shadow/`](./shadow) (alias [`harness/`](./harness)) | Surrogate, differentiable backprop, gradient attacks, TFLite export |
| **MCU** | Bare-metal C (TFLM) + Python | [`mcu/`](./mcu) | 22,266 cyc (0.1321 ms), INT8 specialists on STM32F407 (Cortex-M4F, 168.56 MHz) |

## Environment

| Component | Version |
|-----------|---------|
| Rust      | 1.85+   |
| Python    | 3.10+   |
| PyTorch   | 2.x     |
| NumPy     | 2.x     |
| Lean 4    | v4.36.0 |
| ARM GCC   | 13.x (MCU firmware) |
| TFLite    | 2.17.1 (vendored prebuilts) |

## Configuration

All hyperparameters are validated against recommended ranges at startup. Edge:
[`configs/edge_config.json`](./configs/edge_config.json). MCU:
[`configs/mcu_config.json`](./configs/mcu_config.json) (mirror, `W=10`, `D=12`,
per-source `gamma`, `sla_budget_ms=10`).

| Field | Edge default | Description |
|-------|--------------|-------------|
| `W` | `10` | Ring buffer window size |
| `D` | `42` | Feature vector dimension (MCU: `12`) |
| `gamma` | `2.3061` | Phase transition threshold = benign $\varepsilon_p$ P95 (MCU per-source: NSL 0.970, UNSW 0.613) |
| `lambda` | `1.0` | Rotation scaling factor (`configs/edge_config.json`) |
| `k` | `2.0` | Exponential phase growth rate (identifier `Phase::Logarithmic` in Rust) |
| `tau` | `0.75` | Similarity / rejection threshold (`baselines.py`) |
| `delta_theta_max_deg` | `45.0` | Maximum rotation angle ($0.785$\,rad; Exponential branch clamp) |
| `sla_budget_ms` | `50` | Budget-gating deadline (MCU: `10`) |
| `channel_capacity` | `4` | Bounded channel size |

## What reproduces exactly vs. within tolerance

| Quantity | Behavior |
|----------|----------|
| Rust unit tests (47 tests) | Exact (deterministic math) |
| Lean 4 formal proofs (0 sorry, 0 axioms) | Exact (typechecker certified) |
| Cross-language validation (PyTorch vs TFLite FFI) | Max |Δp| = 1.9e-6 float32 |
| MCU DWT latency (22,265.7 cyc / 0.1321 ms) | Exact (hardware DWT counter deterministic) |
| Routing gate accuracy (0.8766) | Exact (deterministic logistic gate, 1/81,239 fallback) |
| INT8 specialist accuracy (NSL 0.9091 / UNSW 0.8578) | Exact (quantized inference) |
| Adaptive-vulnerability gate (N=800) | Within tolerance (PGD random-start) |
| Baseline battery (defense-success rates) | Within tolerance (PGD random-start) |

## MCU tier — deployment design

### Host-side pipeline (run order)

1. **Feature mapping** — `map_features.py` → `unify_categoricals.py` →
   `fit_unified_scaler.py`: NSL-KDD + UNSW-NB15 onto a shared 12-dim overlap
   space.
2. **`downselect_dims.py`** — structure-probe surrogate retains 12 dims (Edge
   `d=42` semantics at MCU scale).
3. **`qat_export_specialists.py`** — per-source QAT INT8 specialists
   (`d=12→16→1`) → `models/mcu_specialist_*.tflite`.
4. **`recalibrate_gamma.py`** — per-source `gamma` = clean-benign `epsilon_p`
   P95 + FPR (Edge `2.3061` does not transfer).
5. **`adaptive_attacker_gate.py`** — instruction-accurate INT8 replica of the
   deployed specialists; reproduces the Edge gate
   (vulnerable-basis naive-vs-adaptive `gap > 0.02` → fixed-basis).
6. **`recheck_gate_n800.py`** — Edge sample-size discipline, N=800 under the
   `|gap|>0.02 AND gap/SE>1.0` rule.
7. **`train_routing_gate.py`** — a 21-B ridge-logistic gate (12×1 FC + logistic
   LUT) rebuilds provenance from features at inference time → routing 99.9988%
   (1/81,239), routed accuracy == oracle-provenance == **0.8766**.
8. **`fw_cycle_model.py`** — analytical per-invocation latency from the INT8 op
   graphs on Cortex-M4F @168 MHz.

### Adaptive-vulnerability gate verdict

N=200 gate then N=800 recheck (`mcu/features/attacker_gate_report.json`):

| Source | Coupled-basis (known-vuln control) | Fixed-basis | Verdict |
|--------|------------------------------------|-------------|---------|
| **NSL** (γ=0.970) | gap +0.153..+0.326, **Gap/SE 9–15** | +0.025..+0.045 → +0.025..0 (eps0.2_100 residual, Gap/SE 1.33) | **PASS** (caveat: not perfectly flat at harshest budget) |
| **UNSW** (γ=0.613) | gap ≤0.065 at N=200 → **collapses to noise** at N=800 (max +0.019, Gap/SE ≤0.75) | flat | **NOT confirmed** |

### Baseline battery (n=100/source)

`mcu/features/mcu_tier_baselines.json`:

| Defense | PGD defense-success (NSL / UNSW) | Notes |
|---------|----------------------------------|-------|
| Undefended | 0.08 / 0.13 | |
| **DACM (rotation)** | 0.06 / 0.04 | Cheaply defeated — mirrors Edge 0.06 |
| **Chen query-blinding** | 0.44 / 0.30 | Strongest on-device baseline (counts its own rejection) |
| Input-smoothing | 0.0 / 0.0 | Fully defeated on-device |
| Adv-trained | 0.0 / 0.05 | |

### Firmware & measured on-device performance

Bare-metal TFLM build for the DISCO-F407VG (ADRs 0003/0004, recipe in the
[measurement procedure](docs/mcu-measurement-procedure.md)).

| Stage | Measured Cycles | Time (ms) | % 10 ms SLA |
|---|---|---|---|
| Trajectory Sensing ($T_{sense}$) | 4,705.0 | 0.0279 | 0.279% |
| Rotation Magnitude ($T_{\Delta\theta}$) | 284.3 | 0.0017 | 0.017% |
| Routing Gate ($T_{gate}$) | 117.0 | 0.0007 | 0.007% |
| Givens Rotation (`cosf`/`sinf`, $T_{rotate}$) | 839.1 | 0.0050 | 0.050% |
| INT8 Specialist Inference ($T_{inf}$) | 16,320.3 | 0.0968 | 0.968% |
| **Full Defense Path (Measured Hardware)** | **22,265.7** | **0.1321** | **1.321%** |

## Models & cross-language validation

Deployed classifier: 3.1–4.5 KB TFLite MLP (`d=42→hidden=16`, tanh, sigmoid)
from [`shadow/export_surrogate_to_tflite.py`](./shadow/export_surrogate_to_tflite.py);
TFLite C FFI in [`edge/src/tflite_ffi.rs`](./edge/src/tflite_ffi.rs)
(`--features tflite`, vendored v2.17.1 XNNPACK prebuilts for x86_64 + aarch64).

Cross-language validation (PyTorch vs Python interpreter vs Rust FFI): max
|Δp| = 1.9e-6 float32/dynamic-int8, 1.9e-3 fp16, zero label flips. On-device
latency is far inside the 50 ms Edge SLA on x86_64 and Raspberry Pi 5
(`results/pi/sla_load_test.json`).

## Tests

```bash
cargo test
```

47 tests (`cargo test --all`): momentum, penetration epsilon (orthogonal /
anti-aligned / zero-norm), Givens rotation, phase boundary, budget-gated
fallback, ring-buffer eviction, PCA-2 basis reconstruction, CSV loading.

## Design documents

| Doc | Content |
|-----|---------|
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Edge runtime: pipeline, threads, defense math, backpressure |
| [`docs/adr/`](docs/adr/) | **ADRs** — routing-gate deployment (0001), weight folding (0002), on-device defense + DWT (0003), DMA1 Stream5 ingest (0004), fixed rotation basis (0005), NSL/UNSW as-is (0006) |
| [`docs/postmortems/`](docs/postmortems/) | **Post-mortems** — DWT base bug, DMA stream/clock bug, NDTR rule, DWT code-sinking, OpenOCD sampling stall |
| [`docs/mcu-measurement-procedure.md`](docs/mcu-measurement-procedure.md) | Reproducible SWD recipe + published stage table |

## Reviewer documentation

This artifact includes a complete reviewer documentation suite. Start with
`REVIEWER_GUIDE.md` for navigation guidance. Key documents:

- `CLAIM_MAP.md` — Every paper claim mapped to exact code, output, and evidence
- `PROVENANCE.md` — Methodological evolution and superseded implementations
- `LIMITATIONS.md` — Explicit boundaries and honest limitations
- `VERIFY.md` — Fast verification without full reproduction
- `REPRODUCE.md` — Full reproduction instructions
- `REPRODUCIBILITY_LEVELS.md` — Classification of reproduction guarantees
- `EXPECTED_OUTPUTS.md` — What to expect when running each experiment
- `CITATION_TO_ARTIFACT.md` — Versioning and citation information
- `docs/adr/` — Architectural Decision Records explaining key design choices

## Known gaps / honest limitations

- **DACM rotation is cheaply defeated** by an adaptive PGD attacker on both the
  Edge float model (DS 0.060) and the MCU INT8 specialists (DS 0.06/0.04).
  Chen query-blinding is the strongest on-device baseline.
- **UNSW-NB15 gate non-confirmation.** The adaptive-vulnerability gate does NOT
  confirm on UNSW data at N=800 (Gap/SE ≤ 0.75). The natural geometric
  explanation (gradient-to-query alignment) was measured and **refuted**
  (ADR-0006).
- **MCU T_sense measures compute, not physical RS-232.** The board's ST-Link VCP
  is not wired to USART2 (UM1472 §6.1.3), so the 115200-baud link budget is a
  separate, unmeasured quantity.
- **C&W-L2 is degenerate on INT8.** All deployed INT8 specialists return
  defense-success 1.000 (0 flips) — this is quantized insensitivity, not a
  discriminative baseline. PGD is the on-device discriminator.

## Status

| Area | State |
|------|-------|
| TFLite FFI + PyTorch export (float32 / fp16 / int8) | ✅ Validated cross-language (max |Δp| 1.9e-6) |
| Lean 4 Formal Verification Package (`leanproofs/`) | ✅ 100% Machine-checked (0 sorry, 0 axioms) |
| C&W L2 battery (naive vs adaptive, fixed/attacker-coupled bases) | ✅ |
| MCU QAT full-INT8 + TFLM firmware | ✅ 59.60 KiB flash (61,032 B) / 17.70 KiB SRAM (18,128 B `-DPROD_ONLY`; 1,701 B MIDAS+gate state) |
| On-device DWT latency (50-frame SWD capture) | ✅ 0.1321 ms/frame (22,265.7 mean cyc, 1.321% SLA) |
| Edge Gateway throughput (Pi 5) | ✅ >276,000 QPS (p50: 0.0014 ms, p99: 0.0021 ms) |
| Adaptive-gate + N=800 recheck | ✅ NSL PASS / UNSW not confirmed (ADR-0006) |
| Baseline battery (PGD + C&W) | ✅ |
| W ablation + gradient-to-query alignment | ✅ |

---

## License

[MIT](LICENSE)
