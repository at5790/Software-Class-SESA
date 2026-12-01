from access.geo import distance_km


def providers_in_range(location, providers, radius_km):
    """Ids of ACTIVE providers within radius_km of a location."""
    return [
        p["id"] for p in providers
        if p.get("active", True)
        and distance_km(location, p["location"]) <= radius_km
    ]


def area_has_access(area, providers, radius_km):
    """True if an active provider is within the radius of the area."""
    nearby = providers_in_range(area["location"], providers, radius_km)
    return len(nearby) > 0


def underserved_areas(areas, providers, radius_km):
    """Areas with no active provider within the radius."""
    return [a for a in areas
            if not area_has_access(a, providers, radius_km)]


def baseline_coverage(areas, providers, radius_km):
    """Population and percent covered by existing providers."""
    total = sum(a["population"] for a in areas)
    served = sum(a["population"] for a in areas
                 if area_has_access(a, providers, radius_km))
    return {
        "total_population": total,
        "covered_population": served,
        "coverage_pct": round(100 * served / total, 2) if total else 0.0,
    }


def area_access(area, providers, radius_km):
    """Access report for one area: who is in range."""
    ids = providers_in_range(area["location"], providers, radius_km)
    return {
        "area_id": area["id"],
        "has_access": len(ids) > 0,
        "providers_in_range": ids,
        "radius_km": radius_km,
    }


def nearest_provider(area, providers):
    """The closest active provider to an area, with its distance."""
    best = None
    for p in providers:
        if not p.get("active", True):
            continue
        d = distance_km(area["location"], p["location"])
        if best is None or d < best["distance_km"]:
            best = {"provider_id": p["id"], "distance_km": round(d, 3)}
    return best
