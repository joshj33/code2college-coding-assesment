# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY

# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    amt_days = set()

    for day, name in checkins:
        if name == resolution:
            amt_days.add(day)
    return len(amt_days)


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    checkin_days = set()
    for day, name in checkins:
        if name == resolution:
            year, month, day_of_month = day.split("-")
            checkin_days.add(date(int(year), int(month), int(day_of_month)))

    if not checkin_days:
        return (0, 0)

    sorted_days = sorted(checkin_days)
    longest = 1
    run = 1
    for index in range(1, len(sorted_days)):
        if sorted_days[index] == sorted_days[index - 1] + timedelta(days=1):
            run += 1
        else:
            run = 1
        longest = max(longest, run)

    year, month, day_of_month = today.split("-")
    current_day = date(int(year), int(month), int(day_of_month))
    if current_day not in checkin_days:
        current_day -= timedelta(days=1)

    current = 0
    while current_day in checkin_days:
        current += 1
        current_day -= timedelta(days=1)

    return (longest, current)


# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    checkin_days = set()
    for day, name in checkins:
        if name == resolution:
            year, month, day_of_month = day.split("-")
            checkin_days.add(date(int(year), int(month), int(day_of_month)))

    if not checkin_days:
        return (0, 0)

    year, month, day_of_month = today.split("-")
    today_date = date(int(year), int(month), int(day_of_month))
    if today_date in checkin_days:
        end_date = today_date
    else:
        end_date = today_date - timedelta(days=1)

    current_day = min(checkin_days)
    longest = 0
    run = 0
    frozen_months = set()
    while current_day <= end_date:
        if current_day in checkin_days:
            run += 1
            longest = max(longest, run)
        elif (current_day.year, current_day.month) not in frozen_months:
            frozen_months.add((current_day.year, current_day.month))
        else:
            run = 0
        current_day += timedelta(days=1)

    return (longest, run)


# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    checkin_days = set()
    day_dict = {}
    longest = 0
    current = 0
    year, month, day_of_month = today.split("-")
    today_date = date(int(year), int(month), int(day_of_month))

    for day, name in checkins:
        if name == resolution:
            year, month, day_of_month = day.split("-")
            current_day = date(int(year), int(month), int(day_of_month))
            if current_day <= today_date:
                checkin_days.add(current_day)

    if not checkin_days:
        return (0, 0)

    for current_day in checkin_days:
        monday = current_day - timedelta(days=current_day.weekday())

        if monday not in day_dict:
            day_dict[monday] = 1
        else:
            day_dict[monday] += 1

    first_monday = min(checkin_days)
    first_monday -= timedelta(days=first_monday.weekday())

    today_monday = today_date - timedelta(days=today_date.weekday())

    monday = first_monday

    while monday <= today_monday:
        count = day_dict.get(monday, 0)

        if count >= per_week:
            current += 1
            longest = max(longest, current)
        elif monday != today_monday:
            current = 0

        monday += timedelta(days=7)

    return (longest, current)



# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    year, month, day_of_month = today.split("-")
    today_date = date(int(year), int(month), int(day_of_month))
    normalized_goals = {name.strip().lower(): goal for name, goal in goals.items()}
    checkins = []
    bad_lines = []

    for line_number, line in enumerate(lines, start=1):
        parts = line.split(",")
        if len(parts) != 2:
            bad_lines.append(line_number)
            continue

        date_text = parts[0].strip()
        resolution = parts[1].strip().lower()
        if not resolution or resolution not in normalized_goals:
            bad_lines.append(line_number)
            continue

        if date_text.lower() == "undo":
            for index in range(len(checkins) - 1, -1, -1):
                if checkins[index][1] == resolution:
                    del checkins[index]
                    break
            else:
                bad_lines.append(line_number)
            continue

        try:
            if "-" in date_text:
                date_parts = date_text.split("-")
                if (
                    len(date_parts) != 3
                    or len(date_parts[0]) != 4
                    or len(date_parts[1]) != 2
                    or len(date_parts[2]) != 2
                ):
                    raise ValueError
                year, month, day_of_month = (int(part) for part in date_parts)
            elif "/" in date_text:
                date_parts = date_text.split("/")
                if (
                    len(date_parts) != 3
                    or len(date_parts[2]) != 4
                    or not all(1 <= len(part) <= 2 for part in date_parts[:2])
                ):
                    raise ValueError
                month, day_of_month, year = (int(part) for part in date_parts)
            else:
                raise ValueError

            checkin_date = date(year, month, day_of_month)
        except ValueError:
            bad_lines.append(line_number)
            continue

        if checkin_date > today_date:
            bad_lines.append(line_number)
            continue

        formatted_date = (
            f"{checkin_date.year:04d}-{checkin_date.month:02d}-{checkin_date.day:02d}"
        )
        checkins.append((formatted_date, resolution))

    return (checkins, bad_lines)


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, _ = clean_log(lines, goals, today)
    rows = []

    for resolution, goal in goals.items():
        normalized_resolution = resolution.strip().lower()
        days = days_done(checkins, normalized_resolution)
        if goal == "daily":
            longest, current = freeze_streaks(
                checkins, normalized_resolution, today
            )
            unit = "days"
        else:
            longest, current = weekly_streaks(
                checkins, normalized_resolution, goal, today
            )
            unit = "weeks"
        rows.append((normalized_resolution, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
