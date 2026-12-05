"""
Queries for the vaccination_sites collection.
"""
import areas.query as areas_qry
import counties.query as counties_qry
import data.db_connect as dbc
from geo.distance import distance_km

SITES_COLLECTION = 'vaccination_sites'
COUNTY_FIPS = 'county_fips'
ID = 'id'
ACTIVE = 'active'


def get_sites(county_fips=None, db=dbc.SE_DB):
    """Return every site, or only the sites in one county."""
    filt = {COUNTY_FIPS: county_fips} if county_fips else None
    sites = dbc.read(SITES_COLLECTION, db=db, no_id=False, filt=filt)
    # the frontend needs an id for each site, so rename mongo's _id
    for site in sites:
        site[ID] = site.pop(dbc.MONGO_ID)
    return sites


def get_access_providers(county_fips, radius_km, db=dbc.SE_DB):
    """
    Return, as docs/access_contract.md providers {id, active, location},
    every site within radius_km of one of the county's areas. One radius
    query around the county's center finds them, so a few farther sites
    come back too; the access code checks each area's radius itself.
    """
    areas = areas_qry.get_areas(county_fips, db=db)
    if not areas:
        return []
    county = dbc.read_one(counties_qry.COUNTIES_COLLECTION,
                          {dbc.MONGO_ID: county_fips}, db=db)
    center = county[dbc.LOCATION]
    reach = radius_km + max(distance_km(center, area[dbc.LOCATION])
                            for area in areas)
    sites = dbc.read_within(SITES_COLLECTION, center, reach, db=db,
                            no_id=False)
    return [{ID: site[dbc.MONGO_ID],
             ACTIVE: site[ACTIVE],
             dbc.LOCATION: site[dbc.LOCATION]}
            for site in sites]
