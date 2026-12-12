"""Shared form checks used by several controllers."""

import re
from datetime import date, datetime
from urllib.parse import urlparse

from flask import abort, g

from ..models import blocks, categories

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def text(form, key, limit=500):
    """A trimmed text value with a hard length limit."""
    return str(form.get(key, "")).strip()[:limit]


def integer(form, key, default, minimum=None, maximum=None):
    """A safe whole number from a form."""
    try:
        value = int(str(form.get(key, default)).strip())
    except (TypeError, ValueError):
        value = default
    if minimum is not None:
        value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def choice(form, key, options, default):
    """A value that must be in a list of allowed choices."""
    value = str(form.get(key, "")).strip()
    return value if value in options else default


def valid_date(value, *, not_past=False):
    """Return an ISO date or None."""
    try:
        moment = date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None
    if not_past and moment < date.today():
        return None
    return moment.isoformat()


def valid_time(value):
    """Return HH:MM or None."""
    try:
        moment = datetime.strptime(str(value)[:5], "%H:%M")
    except (TypeError, ValueError):
        return None
    return moment.strftime("%H:%M")


def http_url(value, limit=500):
    """Allow only absolute http(s) links for pictures and attachments."""
    value = str(value or "").strip()[:limit]
    if not value:
        return ""
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return ""
    return value


def valid_email(value):
    """A short, simple email check."""
    value = str(value or "").strip().lower()
    return value if EMAIL_RE.match(value) and len(value) <= 190 else ""


def category_id_or_none(form):
    """Read a category id and make sure it really exists."""
    raw = str(form.get("category_id", "")).strip()
    if not raw:
        return None
    try:
        value = int(raw)
    except ValueError:
        return None
    return value if categories.get_by_id(value) else None


def can_view_profile(target):
    """A blocked account or a block in either direction hides the profile."""
    if not target:
        return False
    if g.get("user") and g.user["is_admin"]:
        return True
    if target["is_blocked"]:
        return False
    if g.get("user") is None:
        return True
    me = g.user["id"]
    if me == target["id"]:
        return True
    return not (
        blocks.is_blocked(me, target["id"]) or blocks.is_blocked(target["id"], me)
    )


def ensure_profile_visible(target):
    """Abort with 404 when a profile should stay hidden."""
    if not can_view_profile(target):
        abort(404)


def owned_or_admin(owner_id):
    """True when the signed-in person owns the row or is an admin."""
    return bool(g.get("user") and (g.user["id"] == owner_id or g.user["is_admin"]))


def validate_offer(form):
    """Validate an offer form. Returns (data, errors)."""
    data = {
        "kind": choice(form, "kind", ("teach", "learn"), "teach"),
        "title": text(form, "title", 120),
        "category_id": category_id_or_none(form),
        "description": text(form, "description", 3000),
        "level": choice(
            form, "level", ("beginner", "intermediate", "advanced"), "beginner"
        ),
        "audience": text(form, "audience", 200),
        "duration_minutes": integer(form, "duration_minutes", 60, 15, 480),
        "format": choice(form, "format", ("online", "in_person", "both"), "both"),
        "availability": text(form, "availability", 300),
        "availability_slot": choice(
            form,
            "availability_slot",
            ("weekdays", "weekends", "evenings", "flexible"),
            "flexible",
        ),
        "image_url": http_url(form.get("image_url")),
        "initiative": choice(
            form, "initiative", ("", "connected", "first", "local"), ""
        ),
        "credit_cost": integer(form, "credit_cost", 1, 0, 10),
    }
    if data["initiative"]:
        data["credit_cost"] = 0
    errors = []
    if len(data["title"]) < 5:
        errors.append("Заглавието трябва да е поне 5 знака.")
    if not data["category_id"]:
        errors.append("Избери категория.")
    if len(data["description"]) < 20:
        errors.append("Описанието трябва да е поне 20 знака.")
    if not data["availability"]:
        errors.append("Опиши кога си свободен.")
    return data, errors


def validate_event(form):
    """Validate an event form. Returns (data, errors)."""
    event_date = valid_date(form.get("event_date"), not_past=True)
    start_time = valid_time(form.get("start_time"))
    end_time = valid_time(form.get("end_time"))
    data = {
        "title": text(form, "title", 140),
        "description": text(form, "description", 3000),
        "category_id": category_id_or_none(form),
        "group_id": integer(form, "group_id", 0) or None,
        "initiative": choice(
            form, "initiative", ("", "connected", "first", "local"), ""
        ),
        "event_date": event_date or "",
        "start_time": start_time or "",
        "end_time": end_time or "",
        "venue_type": choice(
            form,
            "venue_type",
            (
                "library",
                "chitalishte",
                "school",
                "university",
                "youth_center",
                "public_space",
                "cultural_center",
                "online",
            ),
            "public_space",
        ),
        "venue_name": text(form, "venue_name", 160),
        "capacity": integer(form, "capacity", 20, 1, 500),
        "is_free": bool(form.get("is_free")),
    }
    errors = []
    if len(data["title"]) < 5:
        errors.append("Заглавието трябва да е поне 5 знака.")
    if len(data["description"]) < 20:
        errors.append("Описанието трябва да е поне 20 знака.")
    if not event_date:
        errors.append("Избери бъдеща дата.")
    if not start_time or not end_time:
        errors.append("Попълни начален и краен час.")
    elif end_time <= start_time:
        errors.append("Крайният час трябва да е след началния.")
    if not data["venue_name"]:
        errors.append("Напиши публично място за срещата.")
    return data, errors


def validate_lesson_request(form, *, default_duration=60):
    """Validate the form that asks a teacher for a lesson."""
    data = {
        "message": text(form, "message", 1000),
        "proposed_date": valid_date(form.get("proposed_date"), not_past=True) or "",
        "proposed_time": valid_time(form.get("proposed_time")) or "",
        "duration_minutes": integer(
            form, "duration_minutes", default_duration, 15, 480
        ),
        "format": choice(form, "format", ("online", "in_person"), "online"),
        "place": text(form, "place", 200),
    }
    errors = []
    if not data["proposed_date"]:
        errors.append("Избери бъдеща дата.")
    if not data["proposed_time"]:
        errors.append("Избери начален час.")
    if data["format"] == "in_person" and not data["place"]:
        errors.append("Напиши публично място за срещата.")
    return data, errors
