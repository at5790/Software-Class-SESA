from collections import defaultdict
from operator import itemgetter

import areas.load as load
import areas.query as qry
import data.db_connect as dbc


def test_get_areas_returns_each_countys_areas(loaded_areas):
    expected = defaultdict(dict)
    for area in load.read_areas():
        del area[dbc.MONGO_ID]
        expected[area['county_fips']][area['geoid']] = area
    for county_fips, areas in expected.items():
        found = qry.get_areas(county_fips, db=dbc.TEST_DB)
        assert {a['geoid']: a for a in found} == areas


def test_get_access_areas_follows_the_contract(loaded_areas):
    """docs/access_contract.md: {id, population, location}."""
    by_id = itemgetter(qry.ID)
    expected = defaultdict(list)
    for area in load.read_areas():
        expected[area[qry.COUNTY_FIPS]].append({
            qry.ID: area[qry.GEOID],
            qry.POPULATION: area[qry.TARGET_POPULATION],
            dbc.LOCATION: area[dbc.LOCATION]})
    for county_fips, areas in expected.items():
        found = qry.get_access_areas(county_fips, db=dbc.TEST_DB)
        assert sorted(found, key=by_id) == sorted(areas, key=by_id)
