# PLAN

## Goal
Build a novel, multi-component prototype that combines:
- **Python** strategy simulation
- **SystemVerilog** quote-risk datapath
- **Verilator-ready** test workflow
- Domain: **crypto trading / market making**

## Deliverables
1. Hardware-style quote/risk core in SystemVerilog
2. SV testbench with edge-case checks
3. Python market simulator + regime classifier + quoting strategy
4. Cross-check logic to ensure Python and RTL formulas stay aligned
5. Tests + CI-friendly local scripts

## Follow-up roadmap
- Integrate real Verilator C++ model bindings for cycle-accurate co-sim
- Add polymarket adapters and market metadata feeds
- Add reinforcement-learning policy head for spread/skew selection
- Export metrics dashboards for drawdown / fill quality / adverse selection
