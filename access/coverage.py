import math

from access import cache
from access.geo import EARTH_RADIUS_KM, distance_km, to_lat_lon

KM_PER_DEGREE = EARTH_RADIUS_KM * math.pi / 180


def within_radius(point_a, point_b, radius_km):
    """True if the two points are within radius_km of each other.

    Skips the full distance math when the latitudes alone already show
    the points are too far apart.
    """
    lat_a = to_lat_lon(point_a)[0]
    lat_b = to_lat_lon(point_b)[0]
    if abs(lat_a - lat_b) * KM_PER_DEGREE > radius_km + 1e-9:
        return False
    return distance_km(point_a, point_b) <= radius_km


def reachable_areas(candidate, areas_to_cover, radius_km):
    """Areas within radius_km of the candidate site."""
    return [
        a for a in areas_to_cover
        if within_radius(candidate["location"], a["location"], radius_km)
    ]


def coverage_matrix(candidates, areas_to_cover, radius_km):
    """candidate id -> set of area ids it can reach."""
    matrix = {}
    for c in candidates:
        reach = reachable_areas(c, areas_to_cover, radius_km)
        matrix[c["id"]] = {a["id"] for a in reach}
    return matrix


def candidate_coverage(candidate, areas_to_cover, radius_km):
    """Areas and population one candidate site can reach."""
    reach = reachable_areas(candidate, areas_to_cover, radius_km)
    return {
        "candidate_id": candidate["id"],
        "area_ids": [a["id"] for a in reach],
        "reachable_population": sum(a["population"] for a in reach),
    }


def cached_coverage_matrix(candidates, areas_to_cover, radius_km):
    """Same as coverage_matrix, but remembers the answer."""
    key = cache.make_key(candidates, areas_to_cover, radius_km)
    matrix = cache.get(key)
    if matrix is None:
        matrix = coverage_matrix(candidates, areas_to_cover, radius_km)
        cache.put(key, matrix)
    return {cid: set(ids) for cid, ids in matrix.items()}
