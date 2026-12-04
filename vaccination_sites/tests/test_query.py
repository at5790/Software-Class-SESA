import data.db_connect as dbc
import vaccination_sites.query as qry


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
