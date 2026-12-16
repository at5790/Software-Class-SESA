"""Queries for the campaigns collection."""
import re

import data.db_connect as dbc
from access.validation import is_number, is_whole

CAMPAIGNS_COLLECTION = 'campaigns'
ID = 'id'
COUNTY = 'county'
STATUS = 'status'
VERSION = 'version'
OBJECTIVES = ('coverage', 'max_coverage')
MAX_INT = 2**63 - 1


def valid_county(value):
    return isinstance(value, str) and bool(re.fullmatch('[0-9]{5}', value))


def positive(value):
    return is_number(value) and 0 < value <= MAX_INT


def validate_campaign(data):
    """Return an error message or None for valid settings."""
    for key in ('available_doses', 'mobile_units', 'max_sites'):
        value = data.get(key)
        if not is_whole(value) or value > MAX_INT:
            return f'{key} must be a whole number within MongoDB range'
        if value < 0:
            return f'{key} cannot be negative'
    if not positive(data.get('radius')):
        return 'radius must be positive'
    if data.get('objective') not in OBJECTIVES:
        return 'objective must be coverage or max_coverage'
    if 'county' in data and not valid_county(data['county']):
        return 'county must be a five-digit FIPS code'


def get_campaigns(filters=None, db=dbc.SE_DB):
    """Return all campaigns matching the supplied filters."""
    rows = dbc.read(CAMPAIGNS_COLLECTION, db=db, no_id=False, filt=filters)
    for row in rows:
        row[ID] = row.pop(dbc.MONGO_ID)
    return rows


def get_campaign(campaign_id, db=dbc.SE_DB):
    """Return one campaign or None."""
    row = dbc.read_one(CAMPAIGNS_COLLECTION, dbc.id_filter(campaign_id), db=db)
    if row:
        row[ID] = row.pop(dbc.MONGO_ID)
    return row


def add_campaign(data, db=dbc.SE_DB):
    """Create a draft and return its id."""
    error = validate_campaign(data)
    if error:
        raise ValueError(error)
    draft = dict(data, status='Draft', deployment_id=None, version=1)
    return str(dbc.create(CAMPAIGNS_COLLECTION, draft, db=db).inserted_id)


def update_campaign(record, changes, db=dbc.SE_DB):
    """Return the updated campaign or None if its version changed."""
    match = dbc.id_filter(record[ID])
    match['version'] = record['version']
    values = dict(changes, version=record['version'] + 1)
    error = validate_campaign({**record, **values})
    if error:
        raise ValueError(error)
    result = dbc.update(CAMPAIGNS_COLLECTION, match, values, db=db)
    if result.matched_count:
        return {**record, **values}


def delete_campaign(campaign_id, db=dbc.SE_DB):
    """Return whether the campaign was deleted."""
    match = dbc.id_filter(campaign_id)
    return bool(dbc.delete(CAMPAIGNS_COLLECTION, match, db=db))
