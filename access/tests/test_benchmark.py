from access.benchmark import make_points, naive_matrix
from access.coverage import coverage_matrix


def test_fast_matrix_matches_naive():
    areas = make_points(200, 1)
    sites = make_points(10, 2)
    assert coverage_matrix(sites, areas, 5) == naive_matrix(sites, areas, 5)
