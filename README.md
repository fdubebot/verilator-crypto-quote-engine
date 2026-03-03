# Verilator Crypto Quote Engine

Hybrid **Python + SystemVerilog** prototype for a low-latency crypto quote/risk core.

## Features

- **RTL quote/risk datapath** (`rtl/quote_risk_core.sv`)
  - Mid-price to bid/ask conversion
  - Inventory skew clamp
  - Volatility-driven spread widening
  - Position-limit quote disable
- **SystemVerilog TB** (`tb/quote_risk_core_tb.sv`)
- **Python reference model** (`python/quote_engine/risk.py`)
- **Deterministic Python↔RTL consistency harness** (`scripts/rtl_python_consistency.py`)
- **Automated tests** (`pytest`)

---

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

Run Python tests:

```bash
pytest -q
```

---

## Verilator checks (exact commands)

### 1) Lint + compile/run TB

```bash
bash scripts/run_sv_checks.sh
```

Internally this runs:

```bash
verilator --lint-only --timing -Wall rtl/quote_risk_core.sv tb/quote_risk_core_tb.sv
verilator --binary --timing -Wall rtl/quote_risk_core.sv tb/quote_risk_core_tb.sv
./obj_dir/Vquote_risk_core_tb
```

Expected output includes:

- `[sv] Verilator lint`
- `TB PASS`
- `[sv] PASS`

### 2) Python↔RTL deterministic vector cross-check

```bash
python scripts/rtl_python_consistency.py --samples 128 --seed 1337
```

Expected output:

- `PASS: matched Python and RTL on 128 deterministic vectors (seed=1337)`

---

## What is validated

For each sampled vector `(mid_px, position, vol_bps)`:

- `enabled`
- `bid`
- `ask`
- `spread_bps`
- `skew_bps`

must match exactly between Python model and compiled Verilator model.

---

## Repository layout

- `rtl/` - SystemVerilog modules
- `tb/` - testbenches
- `python/quote_engine/` - Python reference + strategy/sim helpers
- `scripts/run_sv_checks.sh` - lint + TB run
- `scripts/rtl_python_consistency.py` - deterministic cross-check harness
- `tests/` - pytest suite (includes integration test for cross-check)

---

## Troubleshooting

- **`verilator: command not found`**
  - Install Verilator and ensure it is on `PATH`.

- **`pytest: command not found`**
  - Activate virtualenv and install dev deps:
    - `source .venv/bin/activate`
    - `pip install -e .[dev]`

- **`make: command not found` during Verilator run**
  - Install `make` (required by `verilator --build`).
  - Without `make`, `scripts/run_sv_checks.sh` performs lint only and skips binary simulation.

- **Cross-check test takes longer than unit tests**
  - It compiles RTL with Verilator. Reduce samples for local iteration:
    - `python scripts/rtl_python_consistency.py --samples 16 --seed 1`

- **Different results vs Python model**
  - Verify both sides use integer arithmetic only (no floats).
  - Re-run with same seed to reproduce deterministically.
