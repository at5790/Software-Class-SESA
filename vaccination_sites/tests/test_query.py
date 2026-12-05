import pytest
from bson import ObjectId

import areas.load as areas_load
import areas.query as areas_qry
import data.db_connect as dbc
import vaccination_sites.query as qry

RADIUS_KM = 5  # the default service radius


# every site comes back with a string id and no _id
def test_get_sites_gives_each_site_an_id(loaded_sites):
    sites = qry.get_sites(db=dbc.TEST_DB)
    assert sites
    ids = [site[qry.ID] for site in sites]
    assert all(isinstance(site_id, str) for site_id in ids)
    assert len(set(ids)) == len(ids)
    assert all(dbc.MONGO_ID not in site for site in sites)


# a county only returns its own sites
def test_get_sites_by_county(loaded_sites):
    all_sites = qry.get_sites(db=dbc.TEST_DB)
    county = all_sites[0][qry.COUNTY_FIPS]
    sites = qry.get_sites(county, db=dbc.TEST_DB)
    assert 0 < len(sites) < len(all_sites)
    assert all(site[qry.COUNTY_FIPS] == county for site in sites)


@pytest.fixture(scope='module')
def area_counties():
    """Every county that has areas."""
    return sorted({area[areas_qry.COUNTY_FIPS]
                   for area in areas_load.read_areas()})


def test_providers_follow_the_contract(indexed_areas, indexed_counties,
                                       loaded_sites, area_counties):
    """docs/access_contract.md: {id, active, location}, id the site's."""
    sites = {site[dbc.MONGO_ID]: site
             for site in dbc.read(qry.SITES_COLLECTION, db=dbc.TEST_DB,
                                  no_id=False)}
    for county_fips in area_counties:
        for provider in qry.get_access_providers(county_fips, RADIUS_KM,
                                                 db=dbc.TEST_DB):
            site = sites[provider[qry.ID]]
            assert provider == {qry.ID: site[dbc.MONGO_ID],
                                qry.ACTIVE: site[qry.ACTIVE],
                                dbc.LOCATION: site[dbc.LOCATION]}


def test_providers_include_every_site_an_area_can_reach(
        indexed_areas, indexed_counties, loaded_sites, area_counties):
    """
    MongoDB, queried around every area, gives the sites each area can
    reach, so this doesn't rely on the query's own reach calculation.
    """
    for county_fips in area_counties:
        found = {provider[qry.ID] for provider in qry.get_access_providers(
            county_fips, RADIUS_KM, db=dbc.TEST_DB)}
        for area in areas_qry.get_areas(county_fips, db=dbc.TEST_DB):
            near = dbc.read_within(qry.SITES_COLLECTION, area[dbc.LOCATION],
                                   RADIUS_KM, db=dbc.TEST_DB, no_id=False)
            assert {site[dbc.MONGO_ID] for site in near} <= found


def test_inactive_sites_are_still_providers(indexed_areas, indexed_counties,
                                            loaded_sites, area_counties):
    """The access code skips inactive providers itself."""
    county_fips = area_counties[0]
    site_id = qry.get_access_providers(county_fips, RADIUS_KM,
                                       db=dbc.TEST_DB)[0][qry.ID]
    dbc.update(qry.SITES_COLLECTION, {dbc.MONGO_ID: ObjectId(site_id)},
               {qry.ACTIVE: False}, db=dbc.TEST_DB)
    found = {provider[qry.ID]: provider
             for provider in qry.get_access_providers(county_fips, RADIUS_KM,
                                                      db=dbc.TEST_DB)}
    assert found[site_id][qry.ACTIVE] is False


def test_a_county_without_areas_has_no_providers(indexed_areas, loaded_sites,
                                                 area_counties):
    """Out-of-state sites have counties, but those counties have no areas."""
    sites = dbc.read(qry.SITES_COLLECTION, db=dbc.TEST_DB)
    county_fips = min({site[qry.COUNTY_FIPS] for site in sites}
                      - set(area_counties))
    assert qry.get_access_providers(county_fips, RADIUS_KM,
                                    db=dbc.TEST_DB) == []
