"""Small display helpers used by templates."""

from datetime import date, datetime

from flask import url_for

CATEGORY_TONES = {
    "chuzhdi-ezitsi": "teal",
    "tehnologii": "blue",
    "izkustvo": "coral",
    "muzika": "plum",
    "fotografia": "gold",
    "gotvarstvo": "orange",
    "prakticheski": "green",
    "profesionalno": "navy",
    "sport": "red",
    "lichnostno": "sage",
}

MONTHS = (
    "",
    "януари",
    "февруари",
    "март",
    "април",
    "май",
    "юни",
    "юли",
    "август",
    "септември",
    "октомври",
    "ноември",
    "декември",
)

WEEKDAYS = (
    "понеделник",
    "вторник",
    "сряда",
    "четвъртък",
    "петък",
    "събота",
    "неделя",
)


def as_date(value):
    """Turn an ISO date string (or date) into a date, or return None."""
    if not value:
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def format_date(value):
    """28.02.2026"""
    day = as_date(value)
    return day.strftime("%d.%m.%Y") if day else ""


def format_date_long(value):
    """28 февруари 2026"""
    day = as_date(value)
    if not day:
        return ""
    return f"{day.day} {MONTHS[day.month]} {day.year}"


def format_date_weekday(value):
    """събота, 28 февруари 2026"""
    day = as_date(value)
    if not day:
        return ""
    return f"{WEEKDAYS[day.weekday()]}, {day.day} {MONTHS[day.month]} {day.year}"


def format_time(value):
    """09:30"""
    if not value:
        return ""
    return str(value)[:5]


def format_datetime(value):
    """28.02.2026, 09:30"""
    if not value:
        return ""
    raw = str(value)
    if " " in raw:
        raw = raw.replace(" ", "T")
    try:
        moment = datetime.fromisoformat(raw)
    except ValueError:
        return raw
    return f"{moment.day:02d}.{moment.month:02d}.{moment.year} {moment:%H:%M}"


def duration_label(minutes):
    """90 -> 1 ч 30 мин; 60 -> 1 ч; 45 -> 45 мин."""
    try:
        total = int(minutes)
    except (TypeError, ValueError):
        return ""
    hours, rest = divmod(total, 60)
    parts = []
    if hours:
        parts.append(f"{hours} ч")
    if rest:
        parts.append(f"{rest} мин")
    return " ".join(parts) or "0 мин"


def initials(first_name="", last_name=""):
    """Return up to two letters for a picture fallback.

    Accepts either a user row (``user|initials``) or two name strings.
    """
    if hasattr(first_name, "keys"):
        row = first_name
        first_name = row["first_name"] if "first_name" in row.keys() else ""
        last_name = row["last_name"] if "last_name" in row.keys() else ""
    first = (first_name or "").strip()[:1]
    last = (last_name or "").strip()[:1]
    return (first + last).upper() or "О"


def display_name(user):
    """A friendly public name. Minors are shown with a shortened surname."""
    if not user:
        return "Участник"
    first = user["first_name"] if "first_name" in user.keys() else ""
    last = user["last_name"] if "last_name" in user.keys() else ""
    if "is_minor" in user.keys() and user["is_minor"]:
        letter = (last or "").strip()[:1]
        return f"{first} {letter}." if letter else first
    return f"{first} {last}".strip()


def avatar_class(user_id):
    """A stable colour class for a fallback avatar."""
    try:
        return f"avatar--c{int(user_id) % 6}"
    except (TypeError, ValueError):
        return "avatar--c0"


def star_text(rating):
    """Show a rating as filled and empty stars."""
    try:
        value = round(float(rating))
    except (TypeError, ValueError):
        value = 0
    value = max(0, min(5, value))
    return "★" * value + "☆" * (5 - value)


def yes_no(value):
    """Yes/no in Bulgarian."""
    return "Да" if value else "Не"


def asset_url(value):
    """Return a safe URL for a local static path or an absolute http(s) URL."""
    value = str(value or "").strip()
    if not value:
        return ""
    if value.startswith(("http://", "https://", "/")):
        return value
    return url_for("static", filename=value)


def category_tone(slug):
    """A stable colour tone for a category."""
    return CATEGORY_TONES.get(str(slug or ""), "teal")


def _count(value, one, many):
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = 0
    return f"{number} {one if number == 1 else many}"


def credits_label(value):
    """1 кредит / 2 кредита"""
    return _count(value, "кредит", "кредита")


def reviews_label(value):
    """1 отзив / 2 отзива"""
    return _count(value, "отзив", "отзива")


def lessons_label(value):
    """1 проведено обучение / 2 проведени обучения"""
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = 0
    word = "проведено обучение" if number == 1 else "проведени обучения"
    return f"{number} {word}"


def members_label(value):
    """1 член / 2 членове"""
    return _count(value, "член", "членове")


def offers_label(value):
    """1 обява / 2 обяви"""
    return _count(value, "обява", "обяви")


def places_label(value):
    """1 място / 2 места"""
    return _count(value, "място", "места")


def requests_label(value):
    """1 заявка / 2 заявки"""
    return _count(value, "заявка", "заявки")


def today_iso():
    """Today as YYYY-MM-DD."""
    return date.today().isoformat()


def month_shift(year, month, delta):
    """Move a month forward or back and return (year, month)."""
    index = year * 12 + (month - 1) + delta
    return index // 12, index % 12 + 1


def days_in_month(year, month):
    """Number of days in a month."""
    if month == 12:
        return 31
    from datetime import date as date_type

    return (date_type(year, month + 1, 1) - date_type(year, month, 1)).days
