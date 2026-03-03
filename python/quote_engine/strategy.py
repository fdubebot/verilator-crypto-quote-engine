from .risk import RiskConfig, compute_quotes
from .regime import OnlineRegimeClassifier
from .sim import generate_market


def run_episode(steps: int = 300):
    clf = OnlineRegimeClassifier(alpha=0.12)
    cfg = RiskConfig()
    pos = 0
    prev_mid = None
    out = []

    for state in generate_market(steps=steps):
        ret = 0.0 if prev_mid is None else ((state.mid_px - prev_mid) * 10_000) / prev_mid
        regime = clf.update(ret)

        regime_boost = 0
        if regime == "stress":
            regime_boost = 20
        elif regime == "trend":
            regime_boost = 8

        q = compute_quotes(
            mid_px=state.mid_px,
            position=pos,
            vol_bps=state.vol_bps + regime_boost,
            cfg=cfg,
        )

        if q["enabled"]:
            # synthetic fills: if spread is too tight we get filled more
            tight = q["spread_bps"] < 12
            if tight:
                pos += 1
            else:
                pos -= 1 if pos > 0 else 0

            pos = max(-cfg.max_position, min(cfg.max_position, pos))

        out.append({"regime": regime, "position": pos, **q})
        prev_mid = state.mid_px

    return out
