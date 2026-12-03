# REQUIRES MORE EDGE CASES 
import pytest
from unit_assignment import assign_sites


@pytest.fixture
def sample_units():
# creates new list of vans for each test where necessary
    return [
        {"name": "Van 1", "dose_capacity": 100, "active": True},
        {"name": "Van 2", "dose_capacity": 50, "active": True},
        {"name": "Van 3", "dose_capacity": 500, "active": False},
    ]


def test_assign_at_capacity(sample_units):
    # every site fits in some van
    allocations = {"A": 80, "B": 40, "C": 10}
    assignments, unassigned = assign_sites(sample_units, allocations)
    assert assignments == {"Van 1": ["A", "C"], "Van 2": ["B"]}
    assert unassigned == []


def test_inactive_units(sample_units):
    # Van is big enough, but not active
    assignments, unassigned = assign_sites(sample_units, {"A": 200})
    assert unassigned == ["A"]
    assert "Van 3" not in assignments


def test_site_too_big(sample_units):
    # 101 doses is more than the biggest active van (100)
    assignments, unassigned = assign_sites(sample_units, {"A": 101})
    assert assignments == {"Van 1": [], "Van 2": []}
    assert unassigned == ["A"]


def test_exact_fit_is_allowed(sample_units):
    # a site needing exactly the van's capacity still fits
    assignments, unassigned = assign_sites(sample_units, {"A": 100})
    assert assignments == {"Van 1": ["A"], "Van 2": []}
    assert unassigned == []


def test_zero_dose_site(sample_units):
    # a site that needs 0 doses should still be assigned
    assignments, unassigned = assign_sites(sample_units, {"A": 0})
    assert assignments == {"Van 1": ["A"], "Van 2": []}
    assert unassigned == []


def test_no_units_at_all():
    # an empty van list means every site is unassigned
    assignments, unassigned = assign_sites([], {"A": 10})
    assert assignments == {}
    assert unassigned == ["A"]


def test_no_active_units():
    units = [{"name": "Van 1", "dose_capacity": 100, "active": False}]
    assignments, unassigned = assign_sites(units, {"A": 10})
    assert assignments == {}
    assert unassigned == ["A"]


def test_no_sites(sample_units):
    # nothing to assign, so each active van gets an empty list
    assignments, unassigned = assign_sites(sample_units, {})
    assert assignments == {"Van 1": [], "Van 2": []}
    assert unassigned == []


def test_tied_vans_first_van_wins():
    # two vans with equal room: the first one listed gets the first site
    units = [
        {"name": "Van 1", "dose_capacity": 100, "active": True},
        {"name": "Van 2", "dose_capacity": 100, "active": True},
    ]
    assignments, unassigned = assign_sites(units, {"A": 10, "B": 10})
    assert assignments == {"Van 1": ["A"], "Van 2": ["B"]}
    assert unassigned == []

# testing 
def test_assignment_when_larger_site_comes_last():
    units = [
        {"name": "Van 1", "dose_capacity": 100, "active": True},
        {"name": "Van 2", "dose_capacity": 90, "active": True},
    ]

    allocations = {"A": 90, "B": 100}

    assignments, unassigned = assign_sites(units, allocations)

    assert assignments == {"Van 1": ["B"], "Van 2": ["A"]}
    assert unassigned == []


# test failed - assignment algorithm leaves certain cites unassigned because it assigns to the van with most
# remaining capacity , cites are processed in the dictionary order -> can leave large sitees unassigned
