from quote_engine.risk import compute_quotes, RiskConfig
from quote_engine.strategy import run_episode


def test_quotes_disabled_at_limit():
    cfg = RiskConfig(max_position=10)
    q = compute_quotes(mid_px=100_000, position=10, vol_bps=20, cfg=cfg)
    assert not q["enabled"]


def test_bid_ask_ordering():
    cfg = RiskConfig()
    q = compute_quotes(mid_px=100_000, position=0, vol_bps=20, cfg=cfg)
    assert q["enabled"]
    assert q["bid"] < q["ask"]


def test_strategy_runs():
    out = run_episode(steps=50)
    assert len(out) == 50
    assert any(x["enabled"] for x in out)
