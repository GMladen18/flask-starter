from ..db import get_db

REVIEW_SELECT = """
    SELECT r.*,
           u.first_name AS author_first_name, u.last_name AS author_last_name,
           u.avatar_url AS author_avatar, u.is_minor AS author_is_minor,
           l.title AS lesson_title
      FROM reviews r
      JOIN users u ON u.id = r.author_id
      JOIN lessons l ON l.id = r.lesson_id
"""


def create(lesson_id, author_id, rating, comment=""):
    """Add a review only for a completed lesson the author took part in.

    Returns the new review id, or None when the review is not allowed.
    """
    db = get_db()
    lesson = db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if not lesson or lesson["status"] != "completed":
        return None
    if author_id not in (lesson["teacher_id"], lesson["student_id"]):
        return None
    subject_id = (
        lesson["student_id"]
        if author_id == lesson["teacher_id"]
        else lesson["teacher_id"]
    )
    if author_id == subject_id:
        return None
    try:
        value = int(rating)
    except (TypeError, ValueError):
        return None
    if value < 1 or value > 5:
        return None
    try:
        cursor = db.execute(
            """
            INSERT INTO reviews (lesson_id, author_id, subject_id, rating, comment)
            VALUES (?, ?, ?, ?, ?)
            """,
            (lesson_id, author_id, subject_id, value, comment.strip()),
        )
        db.commit()
    except Exception:
        db.rollback()
        return None
    return cursor.lastrowid


def for_user(user_id, limit=20):
    """Reviews about one person, newest first."""
    return (
        get_db()
        .execute(
            REVIEW_SELECT
            + " WHERE r.subject_id = ? ORDER BY r.created_at DESC LIMIT ?",
            (user_id, limit),
        )
        .fetchall()
    )


def for_lesson(lesson_id):
    """Every review left after one lesson."""
    return (
        get_db()
        .execute(
            REVIEW_SELECT + " WHERE r.lesson_id = ? ORDER BY r.created_at ASC",
            (lesson_id,),
        )
        .fetchall()
    )


def has_reviewed(lesson_id, author_id):
    """Return True when the person already reviewed the lesson."""
    row = (
        get_db()
        .execute(
            "SELECT 1 FROM reviews WHERE lesson_id = ? AND author_id = ?",
            (lesson_id, author_id),
        )
        .fetchone()
    )
    return row is not None


def summary(user_id):
    """Average rating and number of reviews."""
    row = (
        get_db()
        .execute(
            "SELECT COALESCE(AVG(rating), 0) AS average, COUNT(*) AS total "
            "FROM reviews WHERE subject_id = ?",
            (user_id,),
        )
        .fetchone()
    )
    return {"average": round(row["average"], 1), "total": row["total"]}


def recent(limit=6):
    """Newest reviews for the public home page."""
    return (
        get_db()
        .execute(REVIEW_SELECT + " ORDER BY r.created_at DESC LIMIT ?", (limit,))
        .fetchall()
    )


def count():
    """How many reviews exist."""
    return get_db().execute("SELECT COUNT(*) AS n FROM reviews").fetchone()["n"]
