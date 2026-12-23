from collections import deque

class RingBuffer:
    def __init__(self, capacity):
        self.buf = deque(maxlen=capacity)

    def push(self, item):
        self.buf.append(item)

    def pop(self):
        return self.buf.popleft() if self.buf else None

    def snapshot(self):
        return list(self.buf)

    def __len__(self):
        return len(self.buf)
