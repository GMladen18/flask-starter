from ..db import get_db

REPORT_SELECT = """
    SELECT r.*,
           u.first_name AS reporter_first_name, u.last_name AS reporter_last_name,
           ru.first_name AS reported_first_name, ru.last_name AS reported_last_name,
           ro.title AS offer_title, re.title AS event_title
      FROM reports r
      JOIN users u ON u.id = r.reporter_id
      LEFT JOIN users ru ON ru.id = r.reported_user_id
      LEFT JOIN offers ro ON ro.id = r.reported_offer_id
      LEFT JOIN events re ON re.id = r.reported_event_id
"""


def create(
    reporter_id,
    reason,
    details="",
    *,
    reported_user_id=None,
    reported_offer_id=None,
    reported_event_id=None,
):
    """Save a report. Returns the new id."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO reports (
            reporter_id, reported_user_id, reported_offer_id, reported_event_id,
            reason, details
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            reporter_id,
            reported_user_id,
            reported_offer_id,
            reported_event_id,
            reason,
            details.strip(),
        ),
    )
    db.commit()
    return cursor.lastrowid


def get_by_id(report_id):
    """Return one report, or None."""
    return get_db().execute(REPORT_SELECT + " WHERE r.id = ?", (report_id,)).fetchone()


def list_all(status=""):
    """Every report, newest first, for the admin panel."""
    sql = REPORT_SELECT
    params = []
    if status:
        sql += " WHERE r.status = ?"
        params.append(status)
    sql += " ORDER BY r.created_at DESC"
    return get_db().execute(sql, params).fetchall()


def set_status(report_id, status):
    """Resolve or dismiss a report."""
    db = get_db()
    db.execute(
        """
        UPDATE reports
           SET status = ?, resolved_at = CURRENT_TIMESTAMP
         WHERE id = ?
        """,
        (status, report_id),
    )
    db.commit()


def count_open():
    """How many reports wait for an admin."""
    return (
        get_db()
        .execute("SELECT COUNT(*) AS n FROM reports WHERE status = 'open'")
        .fetchone()["n"]
    )


def for_user(user_id):
    """Reports sent by one person."""
    return (
        get_db()
        .execute(
            REPORT_SELECT + " WHERE r.reporter_id = ? ORDER BY r.created_at DESC",
            (user_id,),
        )
        .fetchall()
    )
