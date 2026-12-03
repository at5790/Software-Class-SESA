import pytest

import data.db_connect as dbc
import vaccination_sites.load as load
import vaccination_sites.query as qry


@pytest.fixture
def loaded_sites():
    """Load the sites into the test database, and drop them afterwards."""
    load.load_sites(db=dbc.TEST_DB)
    yield
    dbc.drop(qry.SITES_COLLECTION, db=dbc.TEST_DB)
