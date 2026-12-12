from ..db import get_db

EVENT_SELECT = """
    SELECT e.*,
           c.name AS category_name, c.icon AS category_icon,
           c.slug AS category_slug, c.image_url AS category_image,
           u.first_name AS organizer_first_name, u.last_name AS organizer_last_name,
           u.avatar_url AS organizer_avatar, u.verified_adult,
           g.name AS group_name, g.slug AS group_slug,
           (SELECT COUNT(*) FROM event_registrations er
             WHERE er.event_id = e.id AND er.status = 'registered')
               AS registered_count
      FROM events e
      LEFT JOIN categories c ON c.id = e.category_id
      JOIN users u ON u.id = e.organizer_id
      LEFT JOIN interest_groups g ON g.id = e.group_id
"""


def _is_upcoming(row):
    return row is not None


def get_by_id(event_id):
    """Return one event with organizer and registration count."""
    return get_db().execute(EVENT_SELECT + " WHERE e.id = ?", (event_id,)).fetchone()


def search(
    *,
    category_id=None,
    event_date="",
    initiative="",
    query="",
    upcoming=True,
    limit=60,
):
    """Filter public events by category, date, initiative or words."""
    sql = EVENT_SELECT + " WHERE e.status = 'published' AND u.is_blocked = 0"
    params = []
    if upcoming:
        sql += " AND e.event_date >= date('now')"
    if category_id:
        sql += " AND e.category_id = ?"
        params.append(category_id)
    if event_date:
        sql += " AND e.event_date = ?"
        params.append(event_date)
    if initiative in ("connected", "first", "local"):
        sql += " AND e.initiative = ?"
        params.append(initiative)
    if query:
        like = f"%{query}%"
        sql += " AND (e.title LIKE ? OR e.description LIKE ? OR e.venue_name LIKE ?)"
        params.extend([like, like, like])
    sql += " ORDER BY e.event_date ASC, e.start_time ASC LIMIT ?"
    params.append(limit)
    return get_db().execute(sql, params).fetchall()


def latest(limit=3):
    """Nearest upcoming events for the home page."""
    return (
        get_db()
        .execute(
            EVENT_SELECT
            + """
        WHERE e.status = 'published' AND u.is_blocked = 0
          AND e.event_date >= date('now')
        ORDER BY e.event_date ASC, e.start_time ASC
        LIMIT ?
        """,
            (limit,),
        )
        .fetchall()
    )


def for_group(group_id):
    """Upcoming events for one group."""
    return (
        get_db()
        .execute(
            EVENT_SELECT
            + """
        WHERE e.group_id = ? AND e.status = 'published' AND u.is_blocked = 0
        ORDER BY e.event_date ASC, e.start_time ASC
        """,
            (group_id,),
        )
        .fetchall()
    )


def for_organizer(user_id):
    """Events created by one person."""
    return (
        get_db()
        .execute(
            EVENT_SELECT + " WHERE e.organizer_id = ? ORDER BY e.event_date DESC",
            (user_id,),
        )
        .fetchall()
    )


def create(organizer_id, data):
    """Create an event and return its id."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO events (
            title, description, category_id, organizer_id, group_id, initiative,
            event_date, start_time, end_time, venue_type, venue_name, capacity,
            is_free
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["title"].strip(),
            data["description"].strip(),
            data.get("category_id") or None,
            organizer_id,
            data.get("group_id") or None,
            data.get("initiative", ""),
            data["event_date"],
            data["start_time"],
            data["end_time"],
            data.get("venue_type", "public_space"),
            data["venue_name"].strip(),
            int(data.get("capacity") or 20),
            int(bool(data.get("is_free", True))),
        ),
    )
    db.commit()
    return cursor.lastrowid


def update(event_id, data):
    """Change an event."""
    db = get_db()
    db.execute(
        """
        UPDATE events
           SET title = ?, description = ?, category_id = ?, group_id = ?,
               initiative = ?, event_date = ?, start_time = ?, end_time = ?,
               venue_type = ?, venue_name = ?, capacity = ?, is_free = ?
         WHERE id = ?
        """,
        (
            data["title"].strip(),
            data["description"].strip(),
            data.get("category_id") or None,
            data.get("group_id") or None,
            data.get("initiative", ""),
            data["event_date"],
            data["start_time"],
            data["end_time"],
            data.get("venue_type", "public_space"),
            data["venue_name"].strip(),
            int(data.get("capacity") or 20),
            int(bool(data.get("is_free", True))),
            event_id,
        ),
    )
    db.commit()


def cancel(event_id):
    """Cancel a public event."""
    db = get_db()
    db.execute("UPDATE events SET status = 'cancelled' WHERE id = ?", (event_id,))
    db.commit()


def delete(event_id):
    """Delete an event and its registrations."""
    db = get_db()
    db.execute("DELETE FROM events WHERE id = ?", (event_id,))
    db.commit()


def register(event_id, user_id):
    """Reserve a place. Returns 'ok', 'full', 'past' or 'already'."""
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        event = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        if not event or event["status"] != "published":
            db.rollback()
            return "past"
        if event["event_date"] < db.execute("SELECT date('now')").fetchone()[0]:
            db.rollback()
            return "past"
        existing = db.execute(
            "SELECT * FROM event_registrations WHERE event_id = ? AND user_id = ?",
            (event_id, user_id),
        ).fetchone()
        if existing and existing["status"] == "registered":
            db.rollback()
            return "already"
        count = db.execute(
            "SELECT COUNT(*) AS n FROM event_registrations "
            "WHERE event_id = ? AND status = 'registered'",
            (event_id,),
        ).fetchone()["n"]
        if count >= event["capacity"]:
            db.rollback()
            return "full"
        if existing:
            db.execute(
                "UPDATE event_registrations SET status = 'registered' WHERE id = ?",
                (existing["id"],),
            )
        else:
            db.execute(
                "INSERT INTO event_registrations (event_id, user_id) VALUES (?, ?)",
                (event_id, user_id),
            )
        db.commit()
        return "ok"
    except Exception:
        db.rollback()
        return "past"


def unregister(event_id, user_id):
    """Give up a reserved place."""
    db = get_db()
    cursor = db.execute(
        "UPDATE event_registrations SET status = 'cancelled' "
        "WHERE event_id = ? AND user_id = ? AND status = 'registered'",
        (event_id, user_id),
    )
    db.commit()
    return cursor.rowcount == 1


def registration_for(event_id, user_id):
    """Return the registration row, or None."""
    return (
        get_db()
        .execute(
            "SELECT * FROM event_registrations WHERE event_id = ? AND user_id = ?",
            (event_id, user_id),
        )
        .fetchone()
    )


def registrations(event_id):
    """People registered for an event."""
    return (
        get_db()
        .execute(
            """
        SELECT er.*, u.first_name, u.last_name, u.avatar_url, u.is_minor,
               COALESCE((SELECT AVG(r.rating) FROM reviews r
                          WHERE r.subject_id = u.id), 0) AS rating
          FROM event_registrations er
          JOIN users u ON u.id = er.user_id
         WHERE er.event_id = ? AND er.status = 'registered'
         ORDER BY er.created_at ASC
        """,
            (event_id,),
        )
        .fetchall()
    )


def count_upcoming():
    """How many published events are still in the future."""
    return (
        get_db()
        .execute(
            "SELECT COUNT(*) AS n FROM events "
            "WHERE status = 'published' AND event_date >= date('now')"
        )
        .fetchone()["n"]
    )


def volunteer_minutes():
    """Minutes already given at free public workshops in the past."""
    row = (
        get_db()
        .execute(
            """
        SELECT COALESCE(SUM(
                   (CAST(substr(end_time, 1, 2) AS INTEGER) * 60
                    + CAST(substr(end_time, 4, 2) AS INTEGER))
                 - (CAST(substr(start_time, 1, 2) AS INTEGER) * 60
                    + CAST(substr(start_time, 4, 2) AS INTEGER))
               ), 0) AS minutes
          FROM events
         WHERE status = 'published' AND is_free = 1
           AND event_date < date('now')
        """
        )
        .fetchone()
    )
    return max(0, row["minutes"])


def admin_list():
    """Every event for the admin panel."""
    return get_db().execute(EVENT_SELECT + " ORDER BY e.event_date DESC").fetchall()
