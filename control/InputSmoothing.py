"""Time-based motor command slew limiter; never used to delay safety stops."""
import math


class InputSmoothing:
    def __init__(self):
        self.reset()

    def reset(self):
        self.values = (0., 0.)
        self.last = None

    def update(self, target, now, smoothing_ms, ceiling=400, enabled=True):
        if not enabled or not all(math.isfinite(v) for v in target) or not any(target):
            self.reset()
            return (0, 0)
        ceiling = max(0, min(400, ceiling))
        target = tuple(max(-ceiling, min(ceiling, v)) for v in target)
        dt = .02 if self.last is None else max(0., min(.05, now-self.last))
        self.last = now
        if smoothing_ms <= 0:
            self.values = target
        else:
            step = 400 * dt / (smoothing_ms / 1000.)
            result = []
            for old, desired in zip(self.values, target):
                old = max(-ceiling, min(ceiling, old))
                # A reversal must first reach zero; no crossing in a single update.
                goal = 0. if old * desired < 0 else desired
                result.append(old + max(-step, min(step, goal-old)))
            self.values = tuple(result)
        return tuple(round(v) for v in self.values)
