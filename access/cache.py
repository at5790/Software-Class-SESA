"""A small in-memory cache for the coverage matrix."""

_store = {}


def make_key(candidates, areas, radius_km):
    cands = tuple((c["id"], tuple(c["location"]["coordinates"]))
                  for c in candidates)
    ars = tuple((a["id"], tuple(a["location"]["coordinates"]))
                for a in areas)
    return (cands, ars, radius_km)


def get(key):
    return _store.get(key)


def put(key, value):
    _store[key] = value


def size():
    return len(_store)


def clear():
    _store.clear()