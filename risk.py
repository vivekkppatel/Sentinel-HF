"""Paper-only target portfolio gate; no broker integration."""
from math import isfinite

def gate(weights, *, age_seconds, drawdown, daily_loss, paper=True):
    if paper is not True: return False, 'not paper'
    if not all(isfinite(x) for x in [age_seconds, drawdown, daily_loss]): return False, 'invalid state'
    if not 0 <= age_seconds <= 300: return False, 'stale data'
    if not 0 <= drawdown < .05 or not 0 <= daily_loss < .01: return False, 'loss halt'
    if not weights or any(not isfinite(w) or w < 0 or w > .05 for w in weights.values()): return False, 'position limit'
    if sum(weights.values()) > 1 + 1e-12: return False, 'gross limit'
    return True, 'paper target accepted'
