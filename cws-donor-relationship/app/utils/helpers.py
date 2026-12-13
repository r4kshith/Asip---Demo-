from datetime import datetime, date


def format_currency(value):
    """Format a numeric amount as Indian Rupees, e.g. 150000 -> Rs. 1,50,000."""
    if value is None:
        return "Rs. 0"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "Rs. 0"

    is_negative = value < 0
    value = abs(value)
    int_part = int(value)
    s = str(int_part)

    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.insert(0, rest)
        formatted = ",".join(parts) + "," + last3

    result = f"Rs. {formatted}"
    if is_negative:
        result = "-" + result
    return result


def format_date(value, fmt="%d %b %Y"):
    if not value:
        return "-"
    if isinstance(value, (datetime, date)):
        return value.strftime(fmt)
    return str(value)


def time_ago(value):
    """Return a short human string like '5 days ago' for a date/datetime."""
    if not value:
        return "No activity yet"
    if isinstance(value, datetime):
        value = value.date()
    if not isinstance(value, date):
        return str(value)

    today = date.today()
    delta = (today - value).days

    if delta < 0:
        future = abs(delta)
        if future == 0:
            return "Today"
        if future == 1:
            return "Tomorrow"
        return f"In {future} days"
    if delta == 0:
        return "Today"
    if delta == 1:
        return "Yesterday"
    if delta < 30:
        return f"{delta} days ago"
    if delta < 365:
        months = delta // 30
        return f"{months} month{'s' if months != 1 else ''} ago"
    years = delta // 365
    return f"{years} year{'s' if years != 1 else ''} ago"
