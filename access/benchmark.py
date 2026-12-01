"""Time the coverage code on a big made-up map.

Run it with:  python3 -m access.benchmark
"""
import random
import time

from access import cache
from access.coverage import cached_coverage_matrix, coverage_matrix
from access.geo import distance_km


def make_points(count, seed):
    """Random areas or sites spread over New York City."""
    rng = random.Random(seed)
    return [
        {"id": f"x{i}", "population": 100,
         "location": {"type": "Point",
                      "coordinates": [rng.uniform(-74.3, -73.7),
                                      rng.uniform(40.5, 40.9)]}}
        for i in range(count)
    ]


def naive_matrix(sites, areas, radius_km):
    """The plain version: full distance math for every pair."""
    return {
        s["id"]: {a["id"] for a in areas
                  if distance_km(s["location"], a["location"]) <= radius_km}
        for s in sites
    }


def timed(func, *args):
    start = time.perf_counter()
    func(*args)
    return time.perf_counter() - start


def report(label, func, *args):
    print(f"{label:<22}{timed(func, *args):.4f} seconds")


def main():
    areas = make_points(2000, 1)
    sites = make_points(100, 2)
    cache.clear()
    report("plain distance math", naive_matrix, sites, areas, 5)
    report("with latitude skip", coverage_matrix, sites, areas, 5)
    report("cached, first call", cached_coverage_matrix, sites, areas, 5)
    report("cached, second call", cached_coverage_matrix, sites, areas, 5)


if __name__ == "__main__":
    main()
