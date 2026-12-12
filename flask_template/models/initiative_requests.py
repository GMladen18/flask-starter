from ..db import get_db

REQUEST_SELECT = """
    SELECT r.*,
           u.first_name, u.last_name, u.avatar_url, u.is_minor, u.email,
           u.verified_adult
      FROM initiative_requests r
      JOIN users u ON u.id = r.user_id
"""


def create(user_id, data):
    """Save a request for help, volunteering or mentorship."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO initiative_requests (
            initiative, request_type, user_id, on_behalf_name, consent,
            topic, details, preferred_format, availability, city,
            attachment_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Добрич', ?)
        """,
        (
            data["initiative"],
            data["request_type"],
            user_id,
            str(data.get("on_behalf_name", "")).strip(),
            int(bool(data.get("consent"))),
            data["topic"].strip(),
            str(data.get("details", "")).strip(),
            data.get("preferred_format", "in_person"),
            str(data.get("availability", "")).strip(),
            str(data.get("attachment_url", "")).strip(),
        ),
    )
    db.commit()
    return cursor.lastrowid


def get_by_id(request_id):
    """Return one initiative request, or None."""
    return (
        get_db().execute(REQUEST_SELECT + " WHERE r.id = ?", (request_id,)).fetchone()
    )


def for_initiative(initiative, status="", limit=50):
    """Requests for one of the three public initiatives."""
    sql = REQUEST_SELECT + " WHERE r.initiative = ?"
    params = [initiative]
    if status:
        sql += " AND r.status = ?"
        params.append(status)
    sql += " ORDER BY r.created_at DESC LIMIT ?"
    params.append(limit)
    return get_db().execute(sql, params).fetchall()


def for_user(user_id):
    """Requests written by one person."""
    return (
        get_db()
        .execute(
            REQUEST_SELECT + " WHERE r.user_id = ? ORDER BY r.created_at DESC",
            (user_id,),
        )
        .fetchall()
    )


def list_all(status=""):
    """Every request for the admin panel."""
    sql = REQUEST_SELECT
    params = []
    if status:
        sql += " WHERE r.status = ?"
        params.append(status)
    sql += " ORDER BY r.created_at DESC"
    return get_db().execute(sql, params).fetchall()


def set_status(request_id, status):
    """Move a request to open, matched or closed."""
    db = get_db()
    db.execute(
        """
        UPDATE initiative_requests
           SET status = ?, updated_at = CURRENT_TIMESTAMP
         WHERE id = ?
        """,
        (status, request_id),
    )
    db.commit()


def count_open():
    """Open requests across all public initiatives."""
    return (
        get_db()
        .execute("SELECT COUNT(*) AS n FROM initiative_requests WHERE status = 'open'")
        .fetchone()["n"]
    )


def count_by_initiative(initiative):
    """How many open requests one initiative has."""
    return (
        get_db()
        .execute(
            "SELECT COUNT(*) AS n FROM initiative_requests "
            "WHERE initiative = ? AND status = 'open'",
            (initiative,),
        )
        .fetchone()["n"]
    )
