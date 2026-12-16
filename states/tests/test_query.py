from unittest.mock import patch

import data.db_connect as dbc
import states.load as load
import states.query as qry

NY_CODE = 'NY'
TEST_STATES = {NY_CODE: {qry.CODE: NY_CODE}}
READ_DICT = 'data.db_connect.read_dict'


def test_get_states_returns_the_loaded_states_by_code(loaded_states):
    expected = {}
    for doc in load.read_states():
        del doc[dbc.MONGO_ID]
        expected[doc['code']] = doc
    assert qry.get_states(db=dbc.TEST_DB) == expected


@patch(READ_DICT, return_value=TEST_STATES)
def test_get_states_reads_the_db_only_once(mock_read):
    assert qry.get_states(db=dbc.TEST_DB) == TEST_STATES
    assert qry.get_states(db=dbc.TEST_DB) == TEST_STATES
    mock_read.assert_called_once()


@patch(READ_DICT, return_value=TEST_STATES)
def test_clear_cache_makes_get_states_read_again(mock_read):
    qry.get_states(db=dbc.TEST_DB)
    qry.clear_cache()
    qry.get_states(db=dbc.TEST_DB)
    assert mock_read.call_count == 2


@patch(READ_DICT, return_value=TEST_STATES)
def test_each_db_keeps_its_own_states(mock_read):
    qry.get_states(db=dbc.TEST_DB)
    qry.get_states(db=dbc.SE_DB)
    assert mock_read.call_count == 2
