# Reproducibility targets for all paper tables/figures.
#
# Three tiers: Edge (Rust), Shadow (Python), MCU (Python + C firmware).
# Every `reproduce-*` target re-runs the evaluation and writes fresh outputs
# without overwriting the shipped archive.
#
# Runtimes are approximate, measured on a development workstation.

PY ?= python3

.PHONY: help verify smoke verify-lean verify-math \
        reproduce-edge reproduce-shadow reproduce-mcu-pipeline \
        reproduce-gate reproduce-baselines reproduce-ablation \
        reproduce-all clean

help:
	@echo "Targets:"
	@echo "  make verify                  Rust tests + result checks + Lean 4 + math audit"
	@echo "  make verify-lean             Machine-checked Lean 4 formal proofs"
	@echo "  make verify-math             Numerical & symbolic math audit suite"
	@echo "  make smoke                   quick end-to-end check (~1 min)"
	@echo "  make reproduce-edge          Edge tier: tests + MockModel pipeline + harness"
	@echo "  make reproduce-shadow        Shadow tier: attack harness"
	@echo "  make reproduce-mcu-pipeline  MCU host-side pipeline (8 steps)"
	@echo "  make reproduce-gate          Adaptive-vulnerability gate + N=800 recheck"
	@echo "  make reproduce-baselines     MCU baseline battery"
	@echo "  make reproduce-ablation      W ablation"
	@echo "  make reproduce-all           All of the above"
	@echo "  make clean                   Remove fresh outputs"

# --- Verification -----------------------------------------------------------
verify:
	cargo test --all
	@echo "--- Checking result files ---"
	@test -f results/ffi_validation_float32.json && echo "PASS: ffi_validation_float32.json" || echo "MISSING: ffi_validation_float32.json"
	@test -f results/ffi_validation_fp16.json && echo "PASS: ffi_validation_fp16.json" || echo "MISSING: ffi_validation_fp16.json"
	@test -f results/ffi_validation_int8.json && echo "PASS: ffi_validation_int8.json" || echo "MISSING: ffi_validation_int8.json"
	@test -f mcu/features/routing_gate_report.json && echo "PASS: routing_gate_report.json" || echo "MISSING: routing_gate_report.json"
	@test -f mcu/features/attacker_gate_report.json && echo "PASS: attacker_gate_report.json" || echo "MISSING: attacker_gate_report.json"
	@test -f mcu/features/mcu_tier_baselines.json && echo "PASS: mcu_tier_baselines.json" || echo "MISSING: mcu_tier_baselines.json"
	@test -f mcu/features/specialists_cross_eval.json && echo "PASS: specialists_cross_eval.json" || echo "MISSING: specialists_cross_eval.json"
	@test -f mcu/features/w_ablation_report.json && echo "PASS: w_ablation_report.json" || echo "MISSING: w_ablation_report.json"
	@test -f mcu/features/grad_query_alignment.json && echo "PASS: grad_query_alignment.json" || echo "MISSING: grad_query_alignment.json"
	@echo "--- Running Mathematical Audit Suite ---"
	$(PY) leanproofs/verify_math.py
	@echo "--- Verifying Lean 4 Machine-Checked Proofs ---"
	export PATH="$$HOME/.elan/bin:$$PATH" && cd leanproofs && lake build && ./.lake/build/bin/midas_proofs

verify-lean:
	export PATH="$$HOME/.elan/bin:$$PATH" && cd leanproofs && lake build && ./.lake/build/bin/midas_proofs

verify-math:
	$(PY) leanproofs/verify_math.py

# --- Smoke: fastest coverage ------------------------------------------------
# ~1 min. Runs Rust tests + MockModel pipeline.
smoke:
	cargo test --all
	EDGE_CONFIG=configs/edge_config.json cargo run --bin edge

# --- Edge tier --------------------------------------------------------------
# ~15 s. Unit tests + MockModel pipeline + harness tables.
reproduce-edge:
	cargo test --all
	EDGE_CONFIG=configs/edge_config.json cargo run --bin edge
	cargo run --bin edge -- harness

# --- Shadow tier ------------------------------------------------------------
# ~30 min. PGD + C&W attack harness (n=200, two bases, naive + adaptive).
reproduce-shadow:
	$(PY) shadow/run_attacks.py

# --- MCU host-side pipeline -------------------------------------------------
# ~2 hours. Full 8-step pipeline.
reproduce-mcu-pipeline:
	$(PY) mcu/scripts/map_features.py
	$(PY) mcu/scripts/unify_categoricals.py
	$(PY) mcu/scripts/fit_unified_scaler.py
	$(PY) mcu/scripts/downselect_dims.py
	$(PY) mcu/scripts/qat_export_specialists.py
	$(PY) mcu/scripts/recalibrate_gamma.py
	$(PY) mcu/scripts/adaptive_attacker_gate.py
	$(PY) mcu/scripts/recheck_gate_n800.py
	$(PY) mcu/scripts/train_routing_gate.py
	$(PY) mcu/scripts/fw_cycle_model.py

# --- Gate verification ------------------------------------------------------
# ~1 hour. Adaptive-vulnerability gate + N=800 recheck.
reproduce-gate:
	$(PY) mcu/scripts/adaptive_attacker_gate.py
	$(PY) mcu/scripts/recheck_gate_n800.py

# --- Baseline battery -------------------------------------------------------
# ~20 min. Per-source INT8 specialist baselines.
reproduce-baselines:
	$(PY) mcu/scripts/run_mcu_tier_baselines.py

# --- W ablation -------------------------------------------------------------
# ~30 min. Ring-buffer size sweep.
reproduce-ablation:
	$(PY) mcu/scripts/w_ablation.py

# --- Full reproduction ------------------------------------------------------
reproduce-all: reproduce-edge reproduce-shadow reproduce-mcu-pipeline \
	reproduce-baselines reproduce-ablation

# --- Cleanup ----------------------------------------------------------------
clean:
	cargo clean
	rm -rf __pycache__ shadow/__pycache__ mcu/scripts/__pycache__
	rm -rf results/*.repro.* mcu/results/*.repro.*
