from dataclasses import dataclass
import random


@dataclass
class MarketState:
    mid_px: int
    vol_bps: int


def generate_market(steps: int = 200, seed: int = 7):
    random.seed(seed)
    mid = 100_000
    vol = 12
    for _ in range(steps):
        jump = random.randint(-25, 25)
        mid = max(10_000, mid + jump)
        vol = max(1, min(120, vol + random.randint(-3, 3)))
        yield MarketState(mid_px=mid, vol_bps=vol)
