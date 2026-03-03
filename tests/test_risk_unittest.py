import unittest

from quote_engine.risk import compute_quotes, RiskConfig
from quote_engine.strategy import run_episode


class RiskTests(unittest.TestCase):
    def test_quotes_disabled_at_limit(self):
        cfg = RiskConfig(max_position=10)
        q = compute_quotes(mid_px=100_000, position=10, vol_bps=20, cfg=cfg)
        self.assertFalse(q["enabled"])

    def test_bid_ask_ordering(self):
        cfg = RiskConfig()
        q = compute_quotes(mid_px=100_000, position=0, vol_bps=20, cfg=cfg)
        self.assertTrue(q["enabled"])
        self.assertLess(q["bid"], q["ask"])

    def test_strategy_runs(self):
        out = run_episode(steps=50)
        self.assertEqual(len(out), 50)
        self.assertTrue(any(x["enabled"] for x in out))


if __name__ == "__main__":
    unittest.main()
