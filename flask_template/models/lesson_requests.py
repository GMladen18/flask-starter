from ..db import get_db

REQUEST_SELECT = """
    SELECT r.*,
           o.title AS offer_title, o.initiative, o.level, o.credit_cost AS offer_cost,
           o.category_id,
           t.first_name AS teacher_first_name, t.last_name AS teacher_last_name,
           t.is_minor AS teacher_is_minor, t.avatar_url AS teacher_avatar,
           s.first_name AS student_first_name, s.last_name AS student_last_name,
           s.is_minor AS student_is_minor, s.avatar_url AS student_avatar,
           l.id AS lesson_id
      FROM lesson_requests r
      JOIN offers o ON o.id = r.offer_id
      JOIN users t ON t.id = r.teacher_id
      JOIN users s ON s.id = r.requester_id
      LEFT JOIN lessons l ON l.request_id = r.id
"""


def create(offer_id, requester_id, teacher_id, data):
    """Create a pending request and return its id."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO lesson_requests (
            offer_id, requester_id, teacher_id, message, proposed_date,
            proposed_time, duration_minutes, format, place, credit_cost
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            offer_id,
            requester_id,
            teacher_id,
            str(data.get("message", "")).strip(),
            data["proposed_date"],
            data["proposed_time"],
            int(data.get("duration_minutes") or 60),
            data.get("format", "online"),
            str(data.get("place", "")).strip(),
            int(data.get("credit_cost") or 0),
        ),
    )
    db.commit()
    return cursor.lastrowid


def get_by_id(request_id):
    """Return one request with both people and the offer, or None."""
    return (
        get_db().execute(REQUEST_SELECT + " WHERE r.id = ?", (request_id,)).fetchone()
    )


def list_for_user(user_id):
    """Requests sent to or by a person, newest first."""
    return (
        get_db()
        .execute(
            REQUEST_SELECT
            + """
        WHERE r.requester_id = ? OR r.teacher_id = ?
        ORDER BY r.created_at DESC, r.id DESC
        """,
            (user_id, user_id),
        )
        .fetchall()
    )


def pending_for_teacher(user_id):
    """Requests waiting for this teacher's answer."""
    return (
        get_db()
        .execute(
            REQUEST_SELECT
            + """
        WHERE r.teacher_id = ? AND r.status = 'pending'
        ORDER BY r.created_at ASC
        """,
            (user_id,),
        )
        .fetchall()
    )


def pending_count(user_id):
    """How many requests wait for an answer."""
    return (
        get_db()
        .execute(
            "SELECT COUNT(*) AS n FROM lesson_requests "
            "WHERE teacher_id = ? AND status = 'pending'",
            (user_id,),
        )
        .fetchone()["n"]
    )


def accept(request_id, teacher_id):
    """Accept a request and create the confirmed lesson in one step.

    Returns the new lesson id, or None when the request is not this
    teacher's, is not pending, or already has a lesson.
    """
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        request = db.execute(
            """
            SELECT r.*, o.title, o.category_id, o.initiative
              FROM lesson_requests r
              JOIN offers o ON o.id = r.offer_id
             WHERE r.id = ?
            """,
            (request_id,),
        ).fetchone()
        if not request or request["teacher_id"] != teacher_id:
            db.rollback()
            return None
        if request["status"] != "pending":
            db.rollback()
            return None

        is_free = 1 if (request["initiative"] or request["credit_cost"] == 0) else 0
        db.execute(
            """
            UPDATE lesson_requests
               SET status = 'accepted', responded_at = CURRENT_TIMESTAMP
             WHERE id = ?
            """,
            (request_id,),
        )
        cursor = db.execute(
            """
            INSERT INTO lessons (
                request_id, offer_id, teacher_id, student_id, title, category_id,
                lesson_date, start_time, duration_minutes, format, place,
                credit_cost, is_free
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request_id,
                request["offer_id"],
                request["teacher_id"],
                request["requester_id"],
                request["title"],
                request["category_id"],
                request["proposed_date"],
                request["proposed_time"],
                request["duration_minutes"],
                request["format"],
                request["place"],
                request["credit_cost"],
                is_free,
            ),
        )
        db.commit()
        return cursor.lastrowid
    except Exception:
        db.rollback()
        return None


def decline(request_id, teacher_id):
    """Decline a pending request. Returns True when it changed."""
    db = get_db()
    cursor = db.execute(
        """
        UPDATE lesson_requests
           SET status = 'declined', responded_at = CURRENT_TIMESTAMP
         WHERE id = ? AND teacher_id = ? AND status = 'pending'
        """,
        (request_id, teacher_id),
    )
    db.commit()
    return cursor.rowcount == 1


def cancel(request_id, requester_id):
    """Cancel a pending request by the person who sent it."""
    db = get_db()
    cursor = db.execute(
        """
        UPDATE lesson_requests
           SET status = 'cancelled', responded_at = CURRENT_TIMESTAMP
         WHERE id = ? AND requester_id = ? AND status = 'pending'
        """,
        (request_id, requester_id),
    )
    db.commit()
    return cursor.rowcount == 1


def count_pending_for_user(user_id):
    """Requests sent by the user that are still waiting."""
    return (
        get_db()
        .execute(
            "SELECT COUNT(*) AS n FROM lesson_requests "
            "WHERE requester_id = ? AND status = 'pending'",
            (user_id,),
        )
        .fetchone()["n"]
    )
