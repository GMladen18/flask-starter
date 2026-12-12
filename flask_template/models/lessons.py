from datetime import date

from ..db import get_db
from . import credits

LESSON_SELECT = """
    SELECT l.*,
           o.initiative,
           c.name AS category_name,
           t.first_name AS teacher_first_name, t.last_name AS teacher_last_name,
           t.is_minor AS teacher_is_minor, t.avatar_url AS teacher_avatar,
           s.first_name AS student_first_name, s.last_name AS student_last_name,
           s.is_minor AS student_is_minor, s.avatar_url AS student_avatar,
           (SELECT COUNT(*) FROM reviews r WHERE r.lesson_id = l.id) AS review_count
      FROM lessons l
      LEFT JOIN offers o ON o.id = l.offer_id
      LEFT JOIN categories c ON c.id = l.category_id
      JOIN users t ON t.id = l.teacher_id
      JOIN users s ON s.id = l.student_id
"""


def get_by_id(lesson_id):
    """Return one lesson with both people, or None."""
    return get_db().execute(LESSON_SELECT + " WHERE l.id = ?", (lesson_id,)).fetchone()


def for_user(user_id, status=None):
    """Every lesson where the person is teacher or student."""
    sql = LESSON_SELECT + " WHERE (l.teacher_id = ? OR l.student_id = ?)"
    params = [user_id, user_id]
    if status:
        sql += " AND l.status = ?"
        params.append(status)
    sql += " ORDER BY l.lesson_date DESC, l.start_time DESC"
    return get_db().execute(sql, params).fetchall()


def upcoming(user_id, limit=10):
    """Confirmed lessons from today onwards, nearest first."""
    return (
        get_db()
        .execute(
            LESSON_SELECT
            + """
        WHERE (l.teacher_id = ? OR l.student_id = ?)
          AND l.status = 'confirmed'
          AND l.lesson_date >= date('now')
        ORDER BY l.lesson_date ASC, l.start_time ASC
        LIMIT ?
        """,
            (user_id, user_id, limit),
        )
        .fetchall()
    )


def for_month(user_id, first_day, last_day):
    """Confirmed lessons in a date range for the calendar."""
    return (
        get_db()
        .execute(
            LESSON_SELECT
            + """
        WHERE (l.teacher_id = ? OR l.student_id = ?)
          AND l.lesson_date BETWEEN ? AND ?
          AND l.status IN ('confirmed', 'completed')
        ORDER BY l.lesson_date ASC, l.start_time ASC
        """,
            (user_id, user_id, first_day, last_day),
        )
        .fetchall()
    )


def complete(lesson_id, user_id):
    """Mark a lesson as completed and pay the teacher once.

    Only the teacher can do this. Returns 'ok', 'no_credits',
    'not_found' or 'wrong_status'.
    """
    db = get_db()
    lesson = db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if not lesson:
        return "not_found"
    if lesson["teacher_id"] != user_id:
        return "not_found"
    if lesson["status"] != "confirmed":
        return "wrong_status"
    if lesson["lesson_date"] > date.today().isoformat():
        return "too_early"

    if (
        lesson["credit_cost"] > 0
        and not lesson["is_free"]
        and not credits.has_payment(lesson_id)
    ):
        paid = credits.transfer_for_lesson(
            lesson_id,
            lesson["teacher_id"],
            lesson["student_id"],
            lesson["credit_cost"],
            lesson["title"],
        )
        if not paid:
            return "no_credits"

    cursor = db.execute(
        """
        UPDATE lessons
           SET status = 'completed', completed_at = CURRENT_TIMESTAMP
         WHERE id = ? AND status = 'confirmed'
        """,
        (lesson_id,),
    )
    db.commit()
    return "ok" if cursor.rowcount == 1 else "wrong_status"


def cancel(lesson_id, user_id):
    """Cancel a confirmed lesson by a participant."""
    db = get_db()
    cursor = db.execute(
        """
        UPDATE lessons
           SET status = 'cancelled'
         WHERE id = ? AND status = 'confirmed'
           AND (teacher_id = ? OR student_id = ?)
        """,
        (lesson_id, user_id, user_id),
    )
    db.commit()
    return cursor.rowcount == 1


def count_completed():
    """How many lessons have actually taken place."""
    return (
        get_db()
        .execute("SELECT COUNT(*) AS n FROM lessons WHERE status = 'completed'")
        .fetchone()["n"]
    )


def count_confirmed():
    """How many lessons are coming up."""
    return (
        get_db()
        .execute(
            "SELECT COUNT(*) AS n FROM lessons "
            "WHERE status = 'confirmed' AND lesson_date >= date('now')"
        )
        .fetchone()["n"]
    )


def volunteer_minutes():
    """Minutes given for free through completed lessons."""
    row = (
        get_db()
        .execute(
            """
        SELECT COALESCE(SUM(duration_minutes), 0) AS minutes
          FROM lessons
         WHERE status = 'completed' AND is_free = 1
        """
        )
        .fetchone()
    )
    return row["minutes"]


def is_participant(lesson, user_id):
    """Return True when the user took part in the lesson."""
    return bool(lesson and user_id in (lesson["teacher_id"], lesson["student_id"]))
