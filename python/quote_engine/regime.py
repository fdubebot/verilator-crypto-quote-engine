class OnlineRegimeClassifier:
    """
    Tiny online classifier using EWMA of return and abs-return.
    Labels: trend, chop, stress
    """

    def __init__(self, alpha: float = 0.1) -> None:
        self.alpha = alpha
        self.mu = 0.0
        self.abs_mu = 0.0

    def update(self, ret_bps: float) -> str:
        a = self.alpha
        self.mu = (1 - a) * self.mu + a * ret_bps
        self.abs_mu = (1 - a) * self.abs_mu + a * abs(ret_bps)

        if self.abs_mu > 25:
            return "stress"
        if abs(self.mu) > 8:
            return "trend"
        return "chop"
