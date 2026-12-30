import numpy as np
import pandas as pd

from onelap.core import braking_zones, compare, time_delta


def lap(scale=1.0):
    d = np.arange(0, 1001, 10.0)
    v = np.interp(d, [0, 400, 500, 800, 1000], [300, 320, 100, 280, 300])
    br = (d > 400) & (d <= 500)
    t = np.cumsum(np.r_[0, np.diff(d) / (v[1:] / 3.6)]) * scale
    return pd.DataFrame(dict(Distance=d, Speed=v, Brake=br,
                             Throttle=np.where((d > 400) & (d < 600), 0, 100),
                             Time=pd.to_timedelta(t, unit="s")))


def test_one_braking_zone():
    (z,) = braking_zones(lap())
    assert (z["brake_at"], z["min_speed"], z["full_throttle_at"]) == (410, 100, 600)


def test_identical_laps_have_zero_delta():
    assert np.allclose(time_delta(lap(), lap())[1], 0)


def test_slower_lap_loses():
    assert "A gains" in compare(lap(), lap(1.02))[0]
