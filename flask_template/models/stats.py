from ..db import get_db
from . import categories, events, groups, lessons, offers, reports, users


def home_stats():
    """Real numbers from the database for the home page."""
    volunteer_minutes = lessons.volunteer_minutes() + events.volunteer_minutes()
    active_initiatives = (
        get_db()
        .execute(
            """
        SELECT
            (SELECT COUNT(*) FROM initiative_requests WHERE status = 'open')
          + (SELECT COUNT(*) FROM events
              WHERE status = 'published' AND initiative <> ''
                AND event_date >= date('now')) AS n
        """
        )
        .fetchone()["n"]
    )
    return {
        "users": users.count(),
        "offers": offers.count_active(),
        "lessons": lessons.count_completed(),
        "volunteer_hours": round(volunteer_minutes / 60),
        "active_initiatives": active_initiatives,
        "categories": categories.count(),
        "groups": groups.count(),
        "reviews": get_db()
        .execute("SELECT COUNT(*) AS n FROM reviews")
        .fetchone()["n"],
        "upcoming": lessons.count_confirmed(),
    }


def categories_with_counts():
    """Active categories plus their offer counts, including zero counts."""
    counts = {row["category_id"]: row["n"] for row in offers.by_category_counts()}
    rows = []
    for category in categories.get_all(active_only=True):
        item = dict(category)
        item["offer_count"] = counts.get(category["id"], 0)
        rows.append(item)
    return rows


def admin_dashboard():
    """A compact set of numbers for the admin panel."""
    return {
        "users": users.count(),
        "offers": offers.count_active(),
        "lessons": lessons.count_completed(),
        "open_reports": reports.count_open(),
        "events": events.count_upcoming(),
        "groups": groups.count(),
        "credits": get_db()
        .execute(
            "SELECT COALESCE(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END), 0) "
            "AS n FROM credit_transactions"
        )
        .fetchone()["n"],
        "messages": get_db()
        .execute("SELECT COUNT(*) AS n FROM messages")
        .fetchone()["n"],
    }
