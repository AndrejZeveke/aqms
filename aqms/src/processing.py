class EMA:
    def __init__(self, alpha):
        self.alpha = alpha
        self.prev = None

    def update(self, x):
        if self.prev is None:
            self.prev = x
        else:
            self.prev = x * self.alpha + self.prev * (1 - self.alpha)
        return self.prev