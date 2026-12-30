"""Lap analysis: braking zones, driver comparison and plain-language verdicts."""
import numpy as np
import pandas as pd


def braking_zones(lap: pd.DataFrame) -> list[dict]:
    """lap needs Distance (m), Speed (km/h), Throttle (%), Brake (bool)."""
    d, v = lap.Distance.to_numpy(), lap.Speed.to_numpy()
    th, br = lap.Throttle.to_numpy(), lap.Brake.to_numpy(bool)
    zones = []
    for i in np.flatnonzero(br[1:] & ~br[:-1]) + 1:
        j = i
        while j < len(v) - 1 and v[j + 1] <= v[j]:
            j += 1
        k = j
        while k < len(v) - 1 and th[k] < 90:
            k += 1
        zones.append(dict(brake_at=float(d[i]), min_speed=float(v[j]),
                          full_throttle_at=float(d[k])))
    return zones


def time_delta(a: pd.DataFrame, b: pd.DataFrame, step: float = 5.0):
    """Return (distance, delta seconds). Positive means b is behind a."""
    grid = np.arange(0, min(a.Distance.max(), b.Distance.max()), step)
    ta, tb = (np.interp(grid, x.Distance, x.Time.dt.total_seconds()) for x in (a, b))
    return grid, tb - ta


def compare(a, b, name_a="A", name_b="B", window=150.0) -> list[str]:
    grid, delta = time_delta(a, b)
    zb = braking_zones(b)
    out = []
    for n, za in enumerate(braking_zones(a), 1):
        near = [z for z in zb if abs(z["brake_at"] - za["brake_at"]) < window]
        if not near:
            out.append(f"Zone {n}: only {name_a} brakes here.")
            continue
        z = min(near, key=lambda z: abs(z["brake_at"] - za["brake_at"]))
        end = max(za["full_throttle_at"], z["full_throttle_at"])
        start = min(za["brake_at"], z["brake_at"])
        gain = np.interp(end, grid, delta) - np.interp(start, grid, delta)
        winner = name_a if gain > 0 else name_b
        out.append(
            f"Zone {n} ({za['brake_at']:.0f} m): {winner} gains {abs(gain):.3f} s. "
            f"{name_b} vs {name_a}: braking {z['brake_at'] - za['brake_at']:+.0f} m, "
            f"min speed {z['min_speed'] - za['min_speed']:+.0f} km/h, "
            f"full throttle {z['full_throttle_at'] - za['full_throttle_at']:+.0f} m.")
    return out
