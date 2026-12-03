# Provenance

This document records the methodological evolution of the defense platform.
Superseded implementations are retained for scientific provenance and should
not be interpreted as the canonical evaluation pipeline.

## Evolution Timeline

```
Python Shadow Model (PyTorch)
       │
       ├── Surrogate training + gradient attacks
       ├── Naive vs adaptive PGD + C&W harness
       ├── TFLite export (float32 / fp16 / int8)
       ▼
Rust Edge Tier (port)
       │
       ├── Three-thread pipeline (crossbeam channels)
       ├── Budget-gated Givens rotation
       ├── TFLite C FFI behind feature gate
       ├── Cross-language validation (max |Δp| 1.9e-6)
       ▼
MCU Tier (INT8 deployment)
       │
       ├── Feature mapping → shared 12-dim overlap space
       ├── QAT INT8 specialists (per-source)
       ├── Routing gate (21-B logistic)
       ├── Adaptive-vulnerability gate (N=200 → N=800)
       ├── Bare-metal TFLM firmware (DISCO-F407VG)
       ├── DWT measurement + counter cross-checks
       ▼
Final Artifact
```

## Three-Tier Mirroring

The platform implements the **shadow-model porting pattern**: validate in
Python, port to Rust, measure on the μC. Each tier mirrors the defense
pipeline:

| Component | Shadow (Python) | Edge (Rust) | MCU (C + TFLM) |
|-----------|-----------------|-------------|-----------------|
| Ring buffer | `defense.py` | `core/src/ring_buffer.rs` | `mcu/fw/src/defense.c` |
| Momentum + penetration | `defense.py` | `core/src/math.rs` | `mcu/fw/src/defense.c` |
| Givens rotation | `defense.py` | `core/src/rotation.rs` | `mcu/fw/src/defense.c` |
| Inference | PyTorch | `InferenceModel` trait | TFLM interpreter |
| Budget gating | N/A | `edge/src/rotation_thread.rs` | `mcu/fw/src/defense.c` |

## Architectural Decision Records

| ADR | Title | Status |
|-----|-------|--------|
| ADR-0001 | Two-specialist routing-gate deployment | Accepted |
| ADR-0002 | Standardization folding for on-device gate | Accepted |
| ADR-0003 | On-device defense pipeline and DWT measurement | Accepted |
| ADR-0004 | DMA1 Stream5 for USART2 RX ingest | Accepted |
| ADR-0005 | Fixed-basis rotation anchored to manifold centroid | Accepted |
| ADR-0006 | As-is NSL caveat; UNSW not confirmed | Accepted |

Full text in `docs/adr/`.

## Hardware Post-Mortems

Each post-mortem documents a hardware debugging incident with root cause,
symptom, fix, and prevention:

| Post-mortem | Issue |
|-------------|-------|
| DWT base address bug | `DWT_CYCCNT` reads zero after boot — wrong base address |
| DMA stream/clock bug | All-UNSW route bias — DMA1 clock not enabled |
| NDTR write while stream enabled | NDTR register write ignored when stream active |
| DWT window code-sinking | Compiler optimizes DWT reads out of timing window |
| OpenOCD breakpoint sampling stall | OpenOCD halt/resume cycle stalls firmware |

Full text in `docs/postmortems/`.

## Superseded Components

### Gamma Range (0.3–0.7 vs 2.3061)

**Original**: The recommended gamma range 0.3–0.7 corresponds to the single-step
displacement norm on synthetic d=10 data.

**Current**: The deployed value gamma=2.3061 corresponds to the windowed
penetration statistic on real d=42 features (benign P95). These are different
quantities because the epsilon_p definition changed from single-step to windowed.

**Resolution**: The paper's design rule ("phase boundary = 95th pct benign
epsilon_p") is what fixes gamma; the tabulated range was re-expressed for the
current formula as ~[1.4, 3.2].

### Feature Dimension (D=30 → d=42)

**Original**: Some early references used D=30.

**Current**: The deployed classifier and pipeline run at d=42 (configs,
TFLite input). The MCU tier uses d=12 (dimension-selected overlap space).

### Mock Model vs Real TFLite

**Original**: Early Edge-tier development used `MockModel` (synthetic
classifications) for pipeline validation.

**Current**: Production runs use `TfliteModel` (real TFLite C FFI) behind the
`--features tflite` flag. `MockModel` is retained for CI and smoke tests.
