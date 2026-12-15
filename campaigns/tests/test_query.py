from unittest.mock import patch

import pytest

import campaigns.query as qry
import data.db_connect as dbc

CAMPAIGN = {
    'available_doses': 100,
    'mobile_units': 2,
    'max_sites': 2,
    'radius': 5,
    'objective': 'max_coverage',
    'county': '36061',
}

KEY = '507f1f77bcf86cd799439011'


@pytest.mark.parametrize('field, value', [
    ('available_doses', -1),
    ('mobile_units', True),
    ('max_sites', 1.5),
    ('radius', 0),
    ('objective', 'unknown'),
    ('county', '123'),
])
def test_invalid_campaign(field, value):
    with patch.object(dbc, 'create') as create:
        with pytest.raises(ValueError):
            qry.add_campaign({**CAMPAIGN, field: value})
        create.assert_not_called()


@patch.object(dbc, 'create')
def test_add_campaign(create):
    create.return_value.inserted_id = KEY
    assert qry.add_campaign(CAMPAIGN) == KEY
    draft = create.call_args.args[1]
    assert draft['status'] == 'Draft'
    assert draft['version'] == 1
    assert draft['deployment_id'] is None


@patch.object(dbc, 'read_one')
def test_get_campaign(read_one):
    read_one.return_value = {**CAMPAIGN, '_id': KEY}
    assert qry.get_campaign(KEY) == {**CAMPAIGN, 'id': KEY}
    read_one.return_value = None
    assert qry.get_campaign(KEY) is None


@patch.object(dbc, 'read')
def test_get_campaigns(read):
    read.return_value = [{**CAMPAIGN, '_id': KEY}]
    filters = {'county': '36061'}
    assert qry.get_campaigns(filters) == [{**CAMPAIGN, 'id': KEY}]
    assert read.call_args.kwargs['filt'] == filters


@patch.object(dbc, 'update')
def test_update_campaign(update):
    record = {**CAMPAIGN, 'id': KEY, 'version': 1}
    update.return_value.matched_count = 1
    result = qry.update_campaign(record, {'radius': 10})
    assert result['radius'] == 10
    assert result['version'] == 2
    assert update.call_args.args[1]['version'] == 1
    update.return_value.matched_count = 0
    assert qry.update_campaign(record, {'radius': 8}) is None


@patch.object(dbc, 'update')
def test_invalid_update(update):
    record = {**CAMPAIGN, 'id': KEY, 'version': 1}
    with pytest.raises(ValueError):
        qry.update_campaign(record, {'radius': -1})
    update.assert_not_called()


@patch.object(dbc, 'delete')
def test_delete_campaign(delete):
    delete.return_value = 1
    assert qry.delete_campaign(KEY) is True
    delete.return_value = 0
    assert qry.delete_campaign(KEY) is False
    