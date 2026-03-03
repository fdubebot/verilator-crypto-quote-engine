from dataclasses import dataclass


@dataclass(frozen=True)
class RiskConfig:
    base_spread_bps: int = 8
    max_position: int = 200
    inv_sensitivity_bps: int = 30
    vol_widen_bps: int = 40


def _clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, v))


def compute_quotes(
    mid_px: int,
    position: int,
    vol_bps: int,
    cfg: RiskConfig,
) -> dict:
    """
    Integer datapath mirror of RTL behavior.

    prices use fixed-point-ish integer ticks (e.g. 100_000)
    bps math is integer for deterministic reproducibility.
    """
    abs_pos = abs(position)
    if abs_pos >= cfg.max_position:
        return {"enabled": False, "bid": 0, "ask": 0, "spread_bps": 0, "skew_bps": 0}

    spread = cfg.base_spread_bps + (vol_bps * cfg.vol_widen_bps) // 10_000
    skew_raw = (position * cfg.inv_sensitivity_bps) // max(1, cfg.max_position)
    skew = _clamp(skew_raw, -cfg.inv_sensitivity_bps, cfg.inv_sensitivity_bps)

    # Positive position => skew up ask / down bid to encourage inventory reduction
    bid_bps = spread + max(skew, 0)
    ask_bps = spread + max(-skew, 0)

    bid = mid_px - (mid_px * bid_bps) // 10_000
    ask = mid_px + (mid_px * ask_bps) // 10_000

    if bid >= ask:
        ask = bid + 1

    return {
        "enabled": True,
        "bid": bid,
        "ask": ask,
        "spread_bps": spread,
        "skew_bps": skew,
    }
