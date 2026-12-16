"""
Queries for the states collection.
"""
import data.db_connect as dbc

STATES_COLLECTION = 'states'
CODE = 'code'
FIPS = 'fips'

# states don't change while the server runs, so keep them in RAM after the
# first read, one copy per database
_cache = {}


def get_states(db=dbc.SE_DB):
    """Return every state, keyed by its two-letter code."""
    if db not in _cache:
        _cache[db] = dbc.read_dict(STATES_COLLECTION, CODE, db=db)
    return _cache[db]


def clear_cache():
    """Forget the saved states, so the next call reads the database again."""
    _cache.clear()
