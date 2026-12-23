class Quantizer:
    """Имитация АЦП: y = round(x / step) * step, ограничение [vmin, vmax]."""
    def __init__(self, step=0.1, vmin=0.0, vmax=1000.0):
        self.step = step
        self.vmin = vmin
        self.vmax = vmax

    def quantize(self, x):
        x = max(self.vmin, min(self.vmax, x))
        return round(x / self.step) * self.step