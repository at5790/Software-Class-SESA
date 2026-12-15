from routing.scheduler import schedule_visits


def test_schedule_visits():
    unit = {"operating_window": "9 AM - 5 PM"}

    sites = {
        "Site A": {
            "availability": {
                "days": ["Mon", "Wed"],
                "start": "09:00",
                "end": "12:00"
            }
        },
        "Site B": {
            "availability": {
                "days": ["Mon", "Wed"],
                "start": "10:00",
                "end": "17:00"
            }
        }
    }

    result = schedule_visits(unit, ["Site A", "Site B"], sites, "Mon")

    assert result == [
        {"site": "Site A", "start": "09:00", "end": "10:00"},
        {"site": "Site B", "start": "10:00", "end": "11:00"}
    ]


def test_skip_unavailable_day():
    unit = {"operating_window": "9 AM - 5 PM"}

    sites = {
        "Site A": {
            "availability": {
                "days": ["Wed"],
                "start": "09:00",
                "end": "17:00"
            }
        }
    }

    result = schedule_visits(unit, ["Site A"], sites, "Mon")

    assert result == []


def test_skip_site_outside_operating_hours():
    unit = {"operating_window": "9 AM - 12 PM"}

    sites = {
        "Site A": {
            "availability": {
                "days": ["Mon"],
                "start": "11:30",
                "end": "13:00"
            }
        }
    }

    result = schedule_visits(unit, ["Site A"], sites, "Mon")

    assert result == []


def test_site_without_availability():
    unit = {"operating_window": "9 AM - 5 PM"}
    sites = {"Site A": {}}

    result = schedule_visits(unit, ["Site A"], sites, "Mon")

    assert result == [
        {"site": "Site A", "start": "09:00", "end": "10:00"}
    ]
