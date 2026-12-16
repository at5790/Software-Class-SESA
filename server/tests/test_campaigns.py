"""
Tests for the campaign endpoints, on the real query code and MongoDB.

Expected campaigns are read directly from MongoDB, never through the
query functions the endpoints use.
"""
from http.client import (BAD_REQUEST, CONFLICT, CREATED, NO_CONTENT,
                         NOT_FOUND, OK)
from unittest.mock import patch

import pytest
from bson import ObjectId

import campaigns.query as cqry
import data.db_connect as dbc
import server.endpoints as ep

TEST_CLIENT = ep.app.test_client()

MESSAGE = 'message'  # where flask-restx puts the reason for an error
DOSES = 'available_doses'
MAX_SITES = 'max_sites'
CAMPAIGN = {
    DOSES: 1000,
    'mobile_units': 3,
    MAX_SITES: 5,
    'radius': 2.5,
    'objective': cqry.OBJECTIVES[0],
    cqry.COUNTY: '36007',
}
NEGATIVE = -1
NEW_MAX_SITES = 8
FIRST_VERSION = 1
NOT_AN_ID = 'not-an-id'
NOT_A_JSON_OBJECT = 'null'
JSON_TYPE = 'application/json'


@pytest.fixture(autouse=True)
def no_campaigns(endpoints_use_test_db):
    """Start and end every test with no campaigns."""
    dbc.drop(cqry.CAMPAIGNS_COLLECTION, db=dbc.TEST_DB)
    yield
    dbc.drop(cqry.CAMPAIGNS_COLLECTION, db=dbc.TEST_DB)


@pytest.fixture
def saved():
    """A campaign added through the api."""
    return TEST_CLIENT.post(ep.CAMPAIGNS_EP, json=CAMPAIGN).get_json()


def path(campaign_id):
    return f'{ep.CAMPAIGNS_EP}/{campaign_id}'


def stored(campaign_id):
    """The campaign straight from MongoDB, as the api should show it."""
    doc = dbc.read_one(cqry.CAMPAIGNS_COLLECTION,
                       dbc.id_filter(campaign_id), db=dbc.TEST_DB)
    doc[cqry.ID] = doc.pop(dbc.MONGO_ID)
    return doc


def test_add_a_campaign():
    resp = TEST_CLIENT.post(ep.CAMPAIGNS_EP, json=CAMPAIGN)
    assert resp.status_code == CREATED
    body = resp.get_json()
    assert body == stored(body[cqry.ID])
    assert CAMPAIGN.items() <= body.items()
    assert body[cqry.VERSION] == FIRST_VERSION


def test_list_and_get_campaigns(saved):
    resp = TEST_CLIENT.get(ep.CAMPAIGNS_EP)
    assert resp.status_code == OK
    assert resp.get_json()[ep.CAMPAIGNS_RESP] == [saved]
    resp = TEST_CLIENT.get(path(saved[cqry.ID]))
    assert resp.status_code == OK
    assert resp.get_json() == saved


def test_an_invalid_campaign_is_not_added():
    bad = {**CAMPAIGN, DOSES: NEGATIVE}
    resp = TEST_CLIENT.post(ep.CAMPAIGNS_EP, json=bad)
    assert resp.status_code == BAD_REQUEST
    assert resp.get_json()[MESSAGE] == cqry.validate_campaign(bad)
    assert dbc.read(cqry.CAMPAIGNS_COLLECTION, db=dbc.TEST_DB) == []


def test_update_changes_the_field_and_version(saved):
    resp = TEST_CLIENT.put(path(saved[cqry.ID]),
                           json={MAX_SITES: NEW_MAX_SITES})
    assert resp.status_code == OK
    body = resp.get_json()
    assert body == stored(saved[cqry.ID])
    assert body[MAX_SITES] == NEW_MAX_SITES
    assert body[cqry.VERSION] == FIRST_VERSION + 1


def test_an_invalid_change_is_not_made(saved):
    resp = TEST_CLIENT.put(path(saved[cqry.ID]), json={DOSES: NEGATIVE})
    assert resp.status_code == BAD_REQUEST
    assert stored(saved[cqry.ID]) == saved


def test_an_update_that_lost_a_race_is_a_conflict(saved):
    with patch.object(cqry, 'update_campaign', return_value=None):
        resp = TEST_CLIENT.put(path(saved[cqry.ID]),
                               json={MAX_SITES: NEW_MAX_SITES})
    assert resp.status_code == CONFLICT
    assert resp.get_json()[MESSAGE] == ep.CAMPAIGN_CHANGED


def test_delete_a_campaign(saved):
    resp = TEST_CLIENT.delete(path(saved[cqry.ID]))
    assert resp.status_code == NO_CONTENT
    assert TEST_CLIENT.get(path(saved[cqry.ID])).status_code == NOT_FOUND


@pytest.mark.parametrize('campaign_id', [NOT_AN_ID, str(ObjectId())])
def test_an_id_with_no_campaign(campaign_id):
    for resp in (TEST_CLIENT.get(path(campaign_id)),
                 TEST_CLIENT.put(path(campaign_id), json={}),
                 TEST_CLIENT.delete(path(campaign_id))):
        assert resp.status_code == NOT_FOUND
        assert resp.get_json()[MESSAGE] == ep.NO_CAMPAIGN


def test_a_body_that_is_not_a_json_object():
    resp = TEST_CLIENT.post(ep.CAMPAIGNS_EP, data=NOT_A_JSON_OBJECT,
                            content_type=JSON_TYPE)
    assert resp.status_code == BAD_REQUEST
    assert resp.get_json()[MESSAGE] == ep.NOT_AN_OBJECT
