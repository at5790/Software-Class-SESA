from access.geo import distance_km
from access import cache


def reachable_areas(candidate, areas_to_cover, radius_km):
    """Areas within radius_km of the candidate site."""
    return [
        a for a in areas_to_cover
        if distance_km(candidate["location"], a["location"]) <= radius_km
    ]


def coverage_matrix(candidates, areas_to_cover, radius_km):
    """candidate id -> set of area ids it can reach."""
    matrix = {}
    for c in candidates:
        reach = reachable_areas(c, areas_to_cover, radius_km)
        matrix[c["id"]] = {a["id"] for a in reach}
    return matrix


def candidate_coverage(candidate, areas_to_cover, radius_km):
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