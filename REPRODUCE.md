# Reproduction

This guide covers **full reproduction** of the artifact's experiments from
scratch. For fast verification without re-running experiments, see `VERIFY.md`.

## Prerequisites

```bash
# Rust (Edge tier)
rustup update stable    # requires Rust 1.85+
cargo --version         # verify ≥ 1.85

# Python (Shadow + MCU tiers)
python3 -m venv .venv
. .venv/bin/activate
pip install torch numpy scipy pandas

# MCU firmware (optional — requires ARM GCC + DISCO-F407VG board)
arm-none-eabi-gcc --version   # requires 13.x
```

## Edge Tier Reproduction

### Unit Tests (47 tests)

```bash
cargo test --all
```

Expected runtime: ~5 s.

Expected output: `test result: ok. 47 passed; 0 failed`

### MockModel Pipeline

```bash
EDGE_CONFIG=configs/edge_config.json cargo run --bin edge
```

Expected runtime: ~2 s.

Expected output: 200 synthetic samples processed through the three-thread
pipeline with defense metrics printed per frame.

### Attack Harness (LaTeX-ready tables)

```bash
cargo run --bin edge -- harness
```

Expected runtime: ~10 s.

Expected output: CSV + JSON report files in `results/` matching the paper's
defense-success, latency, and PGD-iteration tables.

### TFLite FFI Pipeline (optional — requires vendored TFLite)

```bash
EDGE_CONFIG=configs/edge_config.json \
EDGE_MODEL_PATH=models/classifier_fp16.tflite \
    cargo run --release --features tflite --bin edge
```

Expected runtime: ~3 s.

Expected output: Pipeline runs with the real TFLite classifier. Falls back to
MockModel if the TFLite shared library is not found.

## Shadow Tier Reproduction

### Surrogate Training

```bash
cd shadow
python3 train_real_surrogate.py
```

Expected runtime: ~5–10 min (depends on dataset size and hardware).

Expected output: Trained surrogate weights in `shadow/trained_weights/`.

### TFLite Export

```bash
python3 export_surrogate_to_tflite.py
```

Expected runtime: ~10 s.

Expected output: `models/classifier_float32.tflite`, `models/classifier_fp16.tflite`,
`models/classifier_int8.tflite`.

### Attack Battery (PGD + C&W)

```bash
python3 run_attacks.py
```

Expected runtime: ~15–30 min (n=200, PGD + C&W, naive + adaptive, two bases).

Expected output: Defense-success rates matching `results/defense_success_rate.json`.

### Production-Classifier Attack Battery

```bash
python3 run_attacks_tflite.py
```

Expected runtime: ~30 min.

Expected output: Production-classifier defense-success rates with TFLite FFI
transfer verification.

### Baseline Battery

```bash
python3 run_baselines.py
```

Expected runtime: ~20 min.

Expected output: Baseline comparison (undefended, adv-training, smoothing,
Chen, DACM) matching `results/defense_success_rate.json`.

## MCU Tier Reproduction

### Host-Side Pipeline (run in order)

```bash
cd mcu/scripts

# Step 1: Feature mapping
python3 map_features.py
python3 unify_categoricals.py
python3 fit_unified_scaler.py

# Step 2: Dimension selection
python3 downselect_dims.py

# Step 3: QAT INT8 specialists
python3 qat_export_specialists.py

# Step 4: Per-source gamma recalibration
python3 recalibrate_gamma.py

# Step 5: Adaptive-vulnerability gate (N=200)
python3 adaptive_attacker_gate.py

# Step 6: N=800 recheck
python3 recheck_gate_n800.py

# Step 7: Routing gate
python3 train_routing_gate.py

# Step 8: Cycle-accurate latency model
python3 fw_cycle_model.py
```

Expected runtime: ~1–2 hours total (steps 5–6 dominate, ~30 min each).

Expected output: Reports in `mcu/features/` and timestamped captures in
`mcu/results/`.

### MCU Firmware Build + Flash

```bash
make -C mcu/fw
st-flash write mcu/fw/build/mcu_fw.bin 0x08000000
```

Expected output: `mcu/fw/build/mcu_fw.{elf,bin,hex,map}`.

### DWT Latency Capture

Follow the recipe in `docs/mcu-measurement-procedure.md`:

```bash
openocd -f mcu/openocd/mcu_dump_defense.cfg
python3 mcu/scripts/parse_defense_capture.py \
    /tmp/opencode/stage_cyc.bin /tmp/opencode/route.bin
```

Expected output: Per-stage cycle counts matching the published table
(T_sense 4705, T_theta 284, T_gate 117, T_rotate 839, T_inf 16320).

## Full Reproduction

```bash
make reproduce-all
```

This runs the Edge tests, MockModel pipeline, and the MCU host-side pipeline.
Firmware build and on-device measurement require the DISCO-F407VG board.

## Cleanup

```bash
make clean
```

Removes fresh outputs but preserves canonical archives.
