# Verilator Crypto Quote Engine

A hybrid **Python + SystemVerilog** project for prototyping a low-latency crypto market-making quote engine.

## What this builds

- **SystemVerilog risk/quoting core** (`rtl/quote_risk_core.sv`)
  - Mid-price + base spread → bid/ask quotes
  - Inventory-aware skewing
  - Volatility-aware spread widening
  - Position limits and quote disable gating
- **SV testbench** (`tb/quote_risk_core_tb.sv`) with assertions/checks
- **Python simulation stack** (`python/quote_engine/*`)
  - L2-inspired synthetic market stream generator
  - Simple online regime classifier (trend/chop/stress)
  - Strategy loop that computes quoting intents and compares software vs RTL formula path
- **Automated tests** (`pytest`)

## Project status

This repository is designed for iterative expansion toward a full hardware/software co-simulation stack for crypto or polymarket-style maker strategies.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest -q
```

## Optional: run Verilator checks

```bash
./scripts/run_sv_checks.sh
```

If Verilator is unavailable, script exits with a clear message.

## Structure

- `PLAN.md` - implementation plan for this run
- `rtl/` - SystemVerilog modules
- `tb/` - SV testbenches
- `python/quote_engine/` - Python strategy/sim packages
- `tests/` - Python tests
- `scripts/` - utility scripts
