# Citation

## Artifact Version

Artifact release: v1.0

## Associated Paper

**A Goal, No Way: Systems Feasibility and Adaptive-Robustness Limits of Stateful Fixed-Basis Moving-Target Defense in Embedded Machine Learning**  
*Under submission to IEEE European Symposium on Security and Privacy (EuroS&P)*  
Paper ID: 38

## How to Cite This Artifact

If you reference this artifact in your own work, please cite the associated
paper and link to this repository:

```bibtex
@inproceedings{midas2027agoal,
  title     = {A Goal, No Way: Systems Feasibility and Adaptive-Robustness Limits of Stateful Fixed-Basis Moving-Target Defense in Embedded Machine Learning},
  author    = {Anonymous Author(s)},
  booktitle = {Proceedings of the IEEE European Symposium on Security and Privacy (EuroS\&P)},
  year      = {2027}
}
```

## Component Citation

Individual components may be cited separately:

- **Formal Proofs (Lean 4)**: `leanproofs/` (Lemma 1, Lemma 2, Prop 1, Prop 2, Hardware SLAs)
- **Edge defense runtime**: `edge/src/`, `core/src/` (Multi-threaded Rust pipeline, bounded queues)
- **Shadow / Attack evaluation harness**: `shadow/` (symlinked as `harness/`)
- **MCU deployment pipeline**: `mcu/scripts/` (8 ordered steps)
- **Adaptive-vulnerability gate**: `mcu/scripts/adaptive_attacker_gate.py`, `mcu/scripts/recheck_gate_n800.py`
- **Routing gate**: `mcu/scripts/train_routing_gate.py`
- **TFLM firmware**: `mcu/fw/`
- **DWT measurement procedure**: `docs/mcu-measurement-procedure.md`
- **TFLite cross-language validation**: `shadow/export_surrogate_to_tflite.py`, `edge/src/tflite_ffi.rs`

## Versioning Policy

Semantic versioning with immutable git tags for publication milestones.
