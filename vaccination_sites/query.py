"""
Queries for the vaccination_sites collection.
"""
import data.db_connect as dbc

SITES_COLLECTION = 'vaccination_sites'
COUNTY_FIPS = 'county_fips'
ID = 'id'


def get_sites(county_fips=None, db=dbc.SE_DB):
    """Return every site, or only the sites in one county."""
    filt = {COUNTY_FIPS: county_fips} if county_fips else None
    sites = dbc.read(SITES_COLLECTION, db=db, no_id=False, filt=filt)
    # the frontend needs an id for each site, so rename mongo's _id
    for site in sites:
        site[ID] = site.pop(dbc.MONGO_ID)
    return sites
