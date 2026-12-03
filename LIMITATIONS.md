# Known Limitations

This artifact is a research prototype. It does not provide production-grade
guarantees. Reviewers should understand these boundaries before interpreting
results.

## DACM Rotation Cheaply Defeated

**Status**: Known limitation, honestly reported.

**Description**: The DACM (continuous-rotation) defense is cheaply defeated by
an adaptive PGD attacker. On the Edge float model, adaptive defense-success is
0.060 (PGD eps=0.1, T=50). On the MCU INT8 specialists, adaptive defense-success
is 0.06 (NSL) / 0.04 (UNSW). Adversarial training dominates on PGD (0.705 vs
0.060), and input-smoothing dominates on C&W (1.000 vs 0.520).

**Impact**: The rotation defense is not the strongest defense against any single
attack in isolation. Its defensible value is narrower: (a) no retraining
required, (b) genuine adaptive advantage on the attacker-coupled basis for C&W,
(c) best surrogate-to-production transfer fidelity.

**Mitigation**: The paper's honest-framing pass explicitly states these limits
rather than claiming blanket superiority.

## UNSW Gate Non-Confirmation

**Status**: Known limitation, actively investigated.

**Description**: The adaptive-vulnerability gate does NOT confirm on UNSW-NB15
data. At N=200, the coupled-basis gap is ≤0.065. At N=800 recheck, it collapses
to noise (max +0.019, Gap/SE ≤0.75). The natural geometric explanation
(gradient-to-query alignment) was measured and **refuted**: UNSW shows *more*
gradient energy inside the coupled subspace (0.692 vs NSL 0.279).

**Impact**: The adaptive-vulnerability claim is per-source. NSL: PASS. UNSW:
NOT confirmed. The UNSW non-confirmation remains mechanistically unexplained.

**Mitigation**: ADR-0006 documents the as-is finding and the refuted hypothesis.
The N=800 recheck discipline prevents a false positive.

## MCU Latency Measurement Boundary

**Status**: Known measurement limitation.

**Description**: T_sense measures the ingest **compute** on a simulated-IDLE
path (DMA + parse + window + quantize), not physical RS-232 bytes on PA3. The
board's ST-Link VCP is not wired to USART2 (UM1472 §6.1.3), so physical-link
latency (115200-baud budget ~7 ms for a 76-byte line) is a separate, unmeasured
quantity.

**Impact**: The published 0.0279 ms T_sense is compute-only. Total frame time
including physical link latency would be ~7 ms higher, still within the 10 ms
SLA but with much less margin.

**Mitigation**: `docs/mcu-measurement-procedure.md` documents this boundary
explicitly. The DWT counter is cross-checked via DWT↔SysTick (±3 cyc) and rate
estimation (~168.0 MHz vs Saleae Logic 8, <0.05% error).

## C&W-L2 Degenerate on INT8

**Status**: Inherent limitation of quantized inference.

**Description**: All deployed INT8 specialists return defense-success 1.000
(0 flips) against C&W-L2 (iters=100). This is quantized insensitivity — the
INT8 model is not responsive to C&W's continuous perturbations — not a
discriminative baseline comparison.

**Impact**: C&W-L2 is not a useful attack axis for the MCU tier. PGD is the
on-device discriminator.

**Mitigation**: Reported honestly. C&W results are included for completeness
but flagged as degenerate.

## Cross-Source Specialist Collapse

**Status**: Inherent to specialization approach.

**Description**: Each INT8 specialist is accurate same-source (NSL 0.9091,
UNSW 0.8578) but collapses cross-source (NSL→UNSW 0.3436, UNSW→NSL 0.5213).
This motivates the routing gate but also means that a routing gate failure
(1 in 81,239) maps to a wrong-specialist inference.

**Impact**: Routing gate accuracy is critical. The 21-B logistic gate achieves
99.9988% routing, making this a tail risk only.

**Mitigation**: `mcu/features/specialists_cross_eval.json` documents the
collapse quantitatively. The routing gate is deterministic given features.

## Random-Start Attacks

**Status**: Design choice with reproducibility impact.

**Description**: PGD attacks use unseeded random starts. This is intentional:
it matches the standard evaluation protocol and produces realistic robustness
estimates. However, it introduces run-to-run variance in defense-success rates.

**Impact**: Defense-success rates can vary by ±0.02–0.05 across runs (n=200).
Gate verdicts near the threshold (UNSW) are sensitive to this noise.

**Mitigation**: N=800 recheck discipline and `|gap|>0.02 AND gap/SE>1.0` rule.

## Hardware Requirements

**Status**: Inherent limitation.

**Description**: Full MCU-tier reproduction requires:
- DISCO-F407VG board (STM32F407, Cortex-M4F)
- ARM GCC 13.x cross-compiler
- ST-Link programmer (OpenOCD 0.12.0)
- Optional: Saleae Logic 8 for counter cross-check

Edge tier on Raspberry Pi 5 requires the physical board with the vendored
TFLite aarch64 prebuilts.

**Impact**: Reviewers without the hardware can verify all claims using the
shipped DWT captures, result files, and firmware artifacts.

**Mitigation**: `docs/mcu-measurement-procedure.md` provides the complete
reproducible recipe. All measurement artifacts are archived in `results/hardware/`.
