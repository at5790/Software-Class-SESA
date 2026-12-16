"""
Queries for the counties collection.
"""
import data.db_connect as dbc

COUNTIES_COLLECTION = 'counties'
FIPS = 'fips'
NAME = 'name'
STATE_FIPS = 'state_fips'

# A site farther than this from its county is in the wrong place, such as
# lat/lon swapped or a 0, 0 placeholder.
MAX_KM_FROM_COUNTY = 100

# counties don't change while the server runs, so keep each state's counties
# in RAM after the first read, keyed by (database, state fips)
_cache = {}


def get_counties(state_fips, db=dbc.SE_DB):
    """Return every county in the state with this FIPS code."""
    key = (db, state_fips)
    if key not in _cache:
        _cache[key] = dbc.read(COUNTIES_COLLECTION, db=db,
                               filt={STATE_FIPS: state_fips})
    return _cache[key]


def clear_cache():
    """Forget the saved counties, so the next call reads the database again."""
    _cache.clear()
