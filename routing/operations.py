# Connect unit assignment, route ordering, and visit scheduling.

from routing.unit_assignment import assign_sites
from routing.route_planner import order_sites
from routing.scheduler import schedule_visits


def plan_operations(units, allocations, start_locations,
                    site_locations, sites, day,
                    visit_duration_minutes=60):
    """
    Assign sites to units, order each unit's visits, and schedule them.

    start_locations: unit name -> (longitude, latitude)
    site_locations: site name -> (longitude, latitude)
    sites: site name -> site information, including availability
    """

    assignments, unassigned = assign_sites(units, allocations)

    routes = {}
    schedules = {}

    units_by_name = {}

    for unit in units:
        units_by_name[unit["name"]] = unit

    for unit_name in assignments:
        assigned_sites = assignments[unit_name]

        if not assigned_sites:
            routes[unit_name] = []
            schedules[unit_name] = []
            continue

        if unit_name not in start_locations:
            raise ValueError("Missing starting location for " + unit_name)

        locations = {}

        for site_name in assigned_sites:
            if site_name not in site_locations:
                raise ValueError("Missing location for " + site_name)

            locations[site_name] = site_locations[site_name]

        route = order_sites(start_locations[unit_name], locations)

        schedule = schedule_visits(
            units_by_name[unit_name],
            route,
            sites,
            day,
            visit_duration_minutes
        )

        routes[unit_name] = route
        schedules[unit_name] = schedule

    return {
        "assignments": assignments,
        "unassigned": unassigned,
        "routes": routes,
        "schedules": schedules
    }
