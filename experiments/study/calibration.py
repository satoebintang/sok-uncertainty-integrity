"""Frozen held-out isotonic calibration maps (JSON-serializable, stdlib offline inference).

Fits separate calibration maps for full-context and masked inputs on the clean
calibration split, plus supports evaluating the masked estimator under the shared
full-context map (baseline comparison from v1.0.4).
"""
import hashlib
import json


def _pava_isotonic(xs, ys):
    """Pool-Adjacent-Violators Algorithm (pure Python stdlib, zero external deps).

    Returns sorted unique x breakpoints and non-decreasing fitted y values in [0, 1].
    """
    if len(xs) != len(ys) or not xs:
        raise ValueError("xs and ys must be non-empty and equal length")
    # Group exact duplicate x values by mean y and count weight
    grouped = {}
    for x, y in zip(xs, ys):
        xf, yf = float(x), float(y)
        s, w = grouped.get(xf, (0.0, 0.0))
        grouped[xf] = (s + yf, w + 1.0)
    points = sorted(grouped.items())
    # Each block: [x_min, x_max, sum_y, weight, xs_list]
    blocks = []
    for x, (sy, w) in points:
        blocks.append([x, x, sy, w, [x]])
        while len(blocks) >= 2:
            prev = blocks[-2]
            curr = blocks[-1]
            if prev[2] / prev[3] > curr[2] / curr[3]:
                prev[1] = curr[1]
                prev[2] += curr[2]
                prev[3] += curr[3]
                prev[4].extend(curr[4])
                blocks.pop()
            else:
                break
    x_knots = []
    y_knots = []
    for _, _, sy, w, bxs in blocks:
        val = max(0.0, min(1.0, sy / w))
        for bx in bxs:
            x_knots.append(bx)
            y_knots.append(val)
    return x_knots, y_knots


def fit_isotonic_map(raw_scores, y_true, *, map_id, kind, provenance=None):
    """Fit and freeze a monotonic isotonic map into a JSON-serializable dict."""
    pairs = [(float(x), float(y)) for x, y in zip(raw_scores, y_true) if x is not None and y is not None]
    if not pairs:
        raise ValueError(f"No valid calibration pairs for {map_id}")
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    unique_x = sorted(set(xs))
    degenerate = len(unique_x) <= 1
    if degenerate:
        mean_y = max(0.0, min(1.0, sum(ys) / len(ys)))
        x_knots = [unique_x[0]]
        y_knots = [round(mean_y, 8)]
    else:
        x_knots, y_knots = _pava_isotonic(xs, ys)
        y_knots = [round(v, 8) for v in y_knots]

    body = {
        "kind": kind,
        "map_id": map_id,
        "cal_split_size": len(pairs),
        "n_missing_cal": len(raw_scores) - len(pairs),
        "degenerate_constant": degenerate,
        "x_knots": x_knots,
        "y_knots": y_knots,
        "provenance": provenance or {},
    }
    digest = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    body["sha256"] = digest
    return body


def apply_calibration_map(cal_map, raw_score):
    """Apply a frozen JSON calibration map using linear interpolation + boundary clipping."""
    if raw_score is None:
        return None
    if cal_map.get("kind") == "uncalibrated_raw":
        v = float(raw_score)
        return max(0.0, min(1.0, v))
    xs = cal_map["x_knots"]
    ys = cal_map["y_knots"]
    x = float(raw_score)
    if len(xs) == 1 or x <= xs[0]:
        return float(ys[0])
    if x >= xs[-1]:
        return float(ys[-1])
    # Binary search for interval xs[i] <= x <= xs[i+1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    x0, x1 = xs[lo], xs[hi]
    y0, y1 = ys[lo], ys[hi]
    if x1 == x0:
        return float(y0)
    t = (x - x0) / (x1 - x0)
    return max(0.0, min(1.0, float(y0 + t * (y1 - y0))))
