#!/usr/bin/env bash
set -euo pipefail

if ! command -v verilator >/dev/null 2>&1; then
  echo "[sv] blocker: verilator is not installed" >&2
  exit 2
fi

echo "[sv] Verilator lint"
verilator --lint-only --timing -Wall -Wno-fatal rtl/quote_risk_core.sv tb/quote_risk_core_tb.sv

if ! command -v make >/dev/null 2>&1; then
  echo "[sv] note: 'make' not found; skipping Verilator binary simulation step"
  echo "[sv] lint PASS"
  exit 0
fi

echo "[sv] Verilator build+run testbench"
verilator --binary --timing -Wall -Wno-fatal rtl/quote_risk_core.sv tb/quote_risk_core_tb.sv
./obj_dir/Vquote_risk_core_tb

echo "[sv] PASS"
