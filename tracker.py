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
    year, month, day_of_month = today.split("-")
    today_date = date(int(year), int(month), int(day_of_month))
    today_monday = today_date - timedelta(days=today_date.weekday())

    for day, name in checkins:
        if name == resolution:
            year, month, day_of_month = day.split("-")
            checkin_day = date(int(year), int(month), int(day_of_month))
            if checkin_day <= today_date:
                checkin_days.add(checkin_day)

    if not checkin_days:
        return (0, 0)

    week_days = {}
    for checkin_day in checkin_days:
        monday = checkin_day - timedelta(days=checkin_day.weekday())
        week_days.setdefault(monday, set()).add(checkin_day)

    longest = 0
    run = 0
    current = 0
    monday = min(week_days)
    while monday <= today_monday:
        if len(week_days.get(monday, set())) >= per_week:
            run += 1
            longest = max(longest, run)
            current = run
        elif monday == today_monday:
            # The current week is unfinished, so it cannot break the streak.
            current = run
        else:
            run = 0
            current = 0
        monday += timedelta(days=7)

    return (longest, current)



# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    return None


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    return None


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
