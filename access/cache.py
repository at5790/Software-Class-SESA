"""A small in-memory cache for the coverage matrix."""

_store = {}


def make_key(candidates, areas, radius_km):
    cands = tuple((c["id"], tuple(c["location"]["coordinates"]))
                  for c in candidates)
    ars = tuple((a["id"], tuple(a["location"]["coordinates"]))
                for a in areas)
    return (cands, ars, radius_km)


def get(key):
    """The saved value for a key, or None."""
    return _store.get(key)


def put(key, value):
    """Save a value under a key."""
    _store[key] = value


def size():
    """How many entries are saved."""
    return len(_store)


def clear():
    """Forget everything."""
    _store.clear()
