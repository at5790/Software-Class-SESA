from collections import defaultdict
from unittest.mock import patch

import counties.load as load
import counties.query as qry
import data.db_connect as dbc

NY_FIPS = '36'
NJ_FIPS = '34'
BROOME_FIPS = '36007'
TEST_COUNTIES = [{qry.FIPS: BROOME_FIPS, qry.STATE_FIPS: NY_FIPS}]
READ = 'data.db_connect.read'


def test_get_counties_returns_each_states_counties(loaded_counties):
    expected = defaultdict(dict)
    for county in load.read_counties():
        del county[dbc.MONGO_ID]
        expected[county['state_fips']][county['fips']] = county
    for state_fips, counties in expected.items():
        found = qry.get_counties(state_fips, db=dbc.TEST_DB)
        assert {c['fips']: c for c in found} == counties


@patch(READ, return_value=TEST_COUNTIES)
def test_get_counties_reads_the_db_only_once(mock_read):
    assert qry.get_counties(NY_FIPS, db=dbc.TEST_DB) == TEST_COUNTIES
    assert qry.get_counties(NY_FIPS, db=dbc.TEST_DB) == TEST_COUNTIES
    mock_read.assert_called_once()


@patch(READ, return_value=TEST_COUNTIES)
def test_clear_cache_makes_get_counties_read_again(mock_read):
    qry.get_counties(NY_FIPS, db=dbc.TEST_DB)
    qry.clear_cache()
    qry.get_counties(NY_FIPS, db=dbc.TEST_DB)
    assert mock_read.call_count == 2


@patch(READ, return_value=TEST_COUNTIES)
def test_each_state_and_db_keeps_its_own_counties(mock_read):
    qry.get_counties(NY_FIPS, db=dbc.TEST_DB)
    qry.get_counties(NJ_FIPS, db=dbc.TEST_DB)
    qry.get_counties(NY_FIPS, db=dbc.SE_DB)
    assert mock_read.call_count == 3
