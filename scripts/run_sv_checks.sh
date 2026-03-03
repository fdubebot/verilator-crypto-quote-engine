#!/usr/bin/env bash
set -euo pipefail

if command -v verilator >/dev/null 2>&1; then
  echo "[sv] Verilator syntax/lint check"
  verilator --lint-only -Wall rtl/quote_risk_core.sv tb/quote_risk_core_tb.sv
  echo "[sv] Verilator lint PASS"
elif command -v iverilog >/dev/null 2>&1; then
  echo "[sv] Verilator not found, using iverilog compile smoke test"
  iverilog -g2012 -o /tmp/quote_risk_tb rtl/quote_risk_core.sv tb/quote_risk_core_tb.sv
  vvp /tmp/quote_risk_tb
  echo "[sv] Icarus smoke PASS"
else
  echo "[sv] blocker: neither verilator nor iverilog is installed" >&2
  exit 2
fi
