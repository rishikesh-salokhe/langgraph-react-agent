from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from langchain.tools import tool


@tool
def get_current_datetime(timezone: str = "UTC") -> str:
    """Get the current date and time.
    Pass a timezone like 'Asia/Kolkata', 'America/New_York', 'Europe/London'.
    Defaults to UTC.
    """
    try:
        tz = ZoneInfo(timezone)
        now = datetime.now(tz)
        return (
            f"Current time in {timezone}: "
            f"{now.strftime('%Y-%m-%d %H:%M:%S %Z')} "
            f"(Day: {now.strftime('%A')})"
        )
    except ZoneInfoNotFoundError:
        now = datetime.utcnow()
        return f"Unknown timezone '{timezone}'. UTC: {now.strftime('%Y-%m-%d %H:%M:%S UTC')}"


@tool
def timezone_converter(time_str: str, from_tz: str, to_tz: str) -> str:
    """Convert a time from one timezone to another.
    time_str format: 'YYYY-MM-DD HH:MM' e.g. '2024-12-08 14:30'
    Timezone examples: 'Asia/Kolkata', 'America/New_York', 'Europe/London', 'UTC'
    """
    try:
        dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M")
        from_zone = ZoneInfo(from_tz)
        to_zone = ZoneInfo(to_tz)
        dt_from = dt.replace(tzinfo=from_zone)
        dt_to = dt_from.astimezone(to_zone)
        return f"{time_str} {from_tz} → {dt_to.strftime('%Y-%m-%d %H:%M')} {to_tz}"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def date_calculator(operation: str, date1: str, date2: str = "", days: int = 0) -> str:
    """Perform date calculations.
    Operations:
    - 'diff'    → days between date1 and date2
    - 'add'     → add N days to date1 (set days=N)
    - 'subtract'→ subtract N days from date1 (set days=N)
    - 'weekday' → get the day of week for date1
    All dates in format: YYYY-MM-DD
    """
    try:
        d1 = datetime.strptime(date1, "%Y-%m-%d")
        if operation == "diff":
            d2 = datetime.strptime(date2, "%Y-%m-%d")
            diff = abs((d2 - d1).days)
            return f"Days between {date1} and {date2}: {diff} days ({diff // 7} weeks, {diff % 7} days)"
        elif operation == "add":
            result = d1 + timedelta(days=days)
            return f"{date1} + {days} days = {result.strftime('%Y-%m-%d')} ({result.strftime('%A')})"
        elif operation == "subtract":
            result = d1 - timedelta(days=days)
            return f"{date1} - {days} days = {result.strftime('%Y-%m-%d')} ({result.strftime('%A')})"
        elif operation == "weekday":
            return f"{date1} is a {d1.strftime('%A')}"
        return "Unknown operation. Use: diff, add, subtract, weekday"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def countdown_to_date(target_date: str) -> str:
    """Calculate how much time remains until a future date.
    target_date format: 'YYYY-MM-DD' e.g. '2025-01-01'
    """
    try:
        target = datetime.strptime(target_date, "%Y-%m-%d")
        now = datetime.utcnow()
        diff = target - now
        if diff.total_seconds() < 0:
            return f"{target_date} was {abs(diff.days)} days ago."
        days = diff.days
        hours = diff.seconds // 3600
        minutes = (diff.seconds % 3600) // 60
        return f"Countdown to {target_date}: {days} days, {hours} hours, {minutes} minutes"
    except Exception as e:
        return f"Error: {str(e)}"