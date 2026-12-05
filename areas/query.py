"""
Queries for the areas collection.
"""
import data.db_connect as dbc

AREAS_COLLECTION = 'areas'
COUNTY_FIPS = 'county_fips'
ID = 'id'
GEOID = 'geoid'
POPULATION = 'population'
TARGET_POPULATION = 'target_population'


def get_areas(county_fips, db=dbc.SE_DB):
    """Return every area in the county with this FIPS code."""
    return dbc.read(AREAS_COLLECTION, db=db, filt={COUNTY_FIPS: county_fips})


def get_access_areas(county_fips, db=dbc.SE_DB):
    """
    Return the county's areas as docs/access_contract.md areas,
    {id, population, location}, with population from target_population.
    """
    return [{ID: area[GEOID],
             POPULATION: area[TARGET_POPULATION],
             dbc.LOCATION: area[dbc.LOCATION]}
            for area in get_areas(county_fips, db=db)]
