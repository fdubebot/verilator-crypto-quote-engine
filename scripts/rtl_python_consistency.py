#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import random
import shutil
import subprocess
import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from quote_engine.risk import RiskConfig, compute_quotes


RTL = ROOT / "rtl" / "quote_risk_core.sv"


def _build_simulator(build_dir: Path, binary_name: str = "quote_risk_sim") -> Path:
    harness = build_dir / "rtl_vector_harness.cpp"
    harness.write_text(
        """
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include "Vquote_risk_core.h"
#include "verilated.h"

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "usage: quote_risk_sim <vectors.csv>" << std::endl;
        return 2;
    }
    std::ifstream in(argv[1]);
    if (!in) {
        std::cerr << "cannot open input vectors" << std::endl;
        return 3;
    }

    Vquote_risk_core dut;
    std::string line;
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        std::stringstream ss(line);
        std::string a, b, c;
        if (!std::getline(ss, a, ',')) continue;
        if (!std::getline(ss, b, ',')) continue;
        if (!std::getline(ss, c, ',')) continue;

        uint32_t mid_px = static_cast<uint32_t>(std::stoul(a));
        int16_t position = static_cast<int16_t>(std::stoi(b));
        uint16_t vol_bps = static_cast<uint16_t>(std::stoul(c));

        dut.mid_px = mid_px;
        dut.position = static_cast<uint16_t>(position);
        dut.vol_bps = vol_bps;
        dut.eval();

        std::cout
            << mid_px << ","
            << static_cast<int>(position) << ","
            << vol_bps << ","
            << static_cast<int>(dut.quote_enable) << ","
            << static_cast<uint32_t>(dut.bid_px) << ","
            << static_cast<uint32_t>(dut.ask_px) << ","
            << static_cast<uint32_t>(dut.spread_bps) << ","
            << static_cast<int16_t>(dut.skew_bps)
            << "\n";
    }
    dut.final();
    return 0;
}
        """.strip()
        + "\n",
        encoding="utf-8",
    )

    cmd = [
        "verilator",
        "--cc",
        str(RTL),
        "--exe",
        str(harness),
        "--timing",
        "-Wall",
        "-Wno-fatal",
        "--build",
        "-o",
        binary_name,
    ]
    subprocess.run(cmd, cwd=build_dir, check=True)
    return build_dir / "obj_dir" / binary_name


def run_check(samples: int, seed: int) -> None:
    if shutil.which("verilator") is None:
        raise RuntimeError("verilator is not installed")
    if shutil.which("make") is None:
        raise RuntimeError("make is not installed (required for verilator --build)")

    cfg = RiskConfig()
    rng = random.Random(seed)

    with tempfile.TemporaryDirectory(prefix="rtl_consistency_") as td:
        build_dir = Path(td)
        vectors = build_dir / "vectors.csv"

        with vectors.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            for _ in range(samples):
                mid_px = rng.randint(1_000, 500_000)
                position = rng.randint(-cfg.max_position - 50, cfg.max_position + 50)
                vol_bps = rng.randint(0, 2_000)
                w.writerow([mid_px, position, vol_bps])

        sim = _build_simulator(build_dir)
        proc = subprocess.run([str(sim), str(vectors)], capture_output=True, text=True, check=True)

        mismatches = []
        for line in proc.stdout.splitlines():
            mid_s, pos_s, vol_s, en_s, bid_s, ask_s, spread_s, skew_s = line.split(",")
            mid_px = int(mid_s)
            position = int(pos_s)
            vol_bps = int(vol_s)
            rtl = {
                "enabled": bool(int(en_s)),
                "bid": int(bid_s),
                "ask": int(ask_s),
                "spread_bps": int(spread_s),
                "skew_bps": int(skew_s),
            }
            py = compute_quotes(mid_px=mid_px, position=position, vol_bps=vol_bps, cfg=cfg)
            if rtl != py:
                mismatches.append((mid_px, position, vol_bps, py, rtl))
                if len(mismatches) >= 10:
                    break

        if mismatches:
            msg = [f"Found {len(mismatches)} mismatches (showing up to 10):"]
            for m in mismatches:
                msg.append(str(m))
            raise AssertionError("\n".join(msg))

        print(f"PASS: matched Python and RTL on {samples} deterministic vectors (seed={seed})")


def main() -> int:
    p = argparse.ArgumentParser(description="Cross-check Python and RTL quote/risk outputs")
    p.add_argument("--samples", type=int, default=128)
    p.add_argument("--seed", type=int, default=1337)
    args = p.parse_args()

    run_check(samples=args.samples, seed=args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
