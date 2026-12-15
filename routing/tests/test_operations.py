from routing.operations import plan_operations


def test_plan_operations_connects_all_three_steps():
    units = [
        {
            "name": "Van 1",
            "dose_capacity": 200,
            "active": True,
            "operating_window": "9 AM - 5 PM"
        }
    ]

    allocations = {
        "Site A": 50,
        "Site B": 50,
        "Site C": 50
    }

    start_locations = {
        "Van 1": (0, 0)
    }

    site_locations = {
        "Site A": (2, 0),
        "Site B": (1, 0),
        "Site C": (5, 0)
    }

    sites = {
        "Site A": {
            "availability": {
                "days": ["Mon"],
                "start": "09:00",
                "end": "17:00"
            }
        },
        "Site B": {
            "availability": {
                "days": ["Mon"],
                "start": "09:00",
                "end": "17:00"
            }
        },
        "Site C": {
            "availability": {
                "days": ["Mon"],
                "start": "09:00",
                "end": "17:00"
            }
        }
    }

    result = plan_operations(
        units,
        allocations,
        start_locations,
        site_locations,
        sites,
        "Mon"
    )

    assert result["assignments"] == {
        "Van 1": ["Site A", "Site B", "Site C"]
    }

    assert result["unassigned"] == []

    assert result["routes"] == {
        "Van 1": ["Site B", "Site A", "Site C"]
    }

    assert result["schedules"]["Van 1"] == [
        {"site": "Site B", "start": "09:00", "end": "10:00"},
        {"site": "Site A", "start": "10:00", "end": "11:00"},
        {"site": "Site C", "start": "11:00", "end": "12:00"}
    ]


def test_plan_operations_keeps_unassigned_sites():
    units = [
        {
            "name": "Van 1",
            "dose_capacity": 50,
            "active": True,
            "operating_window": "9 AM - 5 PM"
        }
    ]

    result = plan_operations(
        units,
        {"Site A": 60},
        {},
        {},
        {},
        "Mon"
    )

    assert result["assignments"] == {"Van 1": []}
    assert result["unassigned"] == ["Site A"]
    assert result["routes"] == {"Van 1": []}
    assert result["schedules"] == {"Van 1": []}
