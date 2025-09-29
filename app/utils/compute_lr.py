# app/utils/compute_lr.py
import math
from .settings import DEFAULT_LR_SHRINK, LOG_LR_CAP

def _cap_abs(x: float, cap: float) -> float:
    if x > cap:  return cap
    if x < -cap: return -cap
    return x

def shrink_lr(lr: float, s: float = DEFAULT_LR_SHRINK) -> float:
    """
    Shrink LR in LOG space and cap extremes. Neutral (1.0) stays 1.0.
    """
    lr = max(float(lr), 1e-9)
    if abs(lr - 1.0) < 1e-12:
        return 1.0
    lo = _cap_abs(math.log(lr), LOG_LR_CAP)
    return math.exp(s * lo)

def combine_lrs_multiplicative(lrs) -> float:
    """
    Multiply LRs in log space with caps (numerically stable).
    """
    total_log = 0.0
    for lr in (lrs or [1.0]):
        lr = max(float(lr), 1e-9)
        total_log += _cap_abs(math.log(lr), LOG_LR_CAP)
    return math.exp(_cap_abs(total_log, LOG_LR_CAP))

def lr_from_sens_spec(sens: float, spec: float) -> tuple[float, float]:
    """
    Convenience: compute (lr_pos, lr_neg) from sensitivity/specificity.
    """
    sens = min(max(float(sens), 1e-9), 1 - 1e-9)
    spec = min(max(float(spec), 1e-9), 1 - 1e-9)
    lr_pos = sens / (1 - spec)
    lr_neg = (1 - sens) / spec
    return lr_pos, lr_neg