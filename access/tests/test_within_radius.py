import random

from access.coverage import within_radius
from access.geo import distance_km


def pt(lon, lat):
    return {"type": "Point", "coordinates": [lon, lat]}


def test_close_points():
    assert within_radius(pt(0, 0), pt(0.01, 0), 5)


def test_far_in_latitude_is_skipped():
    assert not within_radius(pt(0, 0), pt(0, 1), 5)


def test_matches_full_distance_check():
    rng = random.Random(7)
    for _ in range(500):
        a = pt(rng.uniform(-1, 1), rng.uniform(-1, 1))
        b = pt(rng.uniform(-1, 1), rng.uniform(-1, 1))
        assert within_radius(a, b, 50) == (distance_km(a, b) <= 50)
