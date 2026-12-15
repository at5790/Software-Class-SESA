# Schedule mobile unit visits within operating hours.

from datetime import datetime


def time_to_minutes(value):
    # Convert a time string into minutes after midnight.
    formats = ["%I %p", "%I:%M %p", "%H:%M"]

    for time_format in formats:
        try:
            parsed = datetime.strptime(value.strip(), time_format)
            return parsed.hour * 60 + parsed.minute
        except ValueError:
            continue

    raise ValueError("Invalid time: " + value)


def format_time(minutes):
    # Convert minutes after midnight back into HH:MM.
    hours = minutes // 60
    remaining_minutes = minutes % 60
    return "{:02d}:{:02d}".format(hours, remaining_minutes)


def schedule_visits(unit, route, sites, day, visit_duration_minutes=60):
    # Schedule sites in route order.
    # Sites that are unavailable or do not fit are skipped.

    window = unit["operating_window"].split(" - ")
    unit_start = time_to_minutes(window[0])
    unit_end = time_to_minutes(window[1])

    current_time = unit_start
    schedule = []

    for site_name in route:
        site = sites[site_name]
        availability = site.get("availability")

        if availability:
            available_days = availability.get("days", [])

            if day not in available_days:
                continue

            site_start = time_to_minutes(availability["start"])
            site_end = time_to_minutes(availability["end"])
        else:
            site_start = unit_start
            site_end = unit_end

        start_time = max(current_time, site_start)
        end_time = start_time + visit_duration_minutes

        if start_time < unit_start:
            start_time = unit_start
            end_time = start_time + visit_duration_minutes

        if end_time <= unit_end and end_time <= site_end:
            schedule.append({
                "site": site_name,
                "start": format_time(start_time),
                "end": format_time(end_time)
            })
            current_time = end_time

    return schedule
