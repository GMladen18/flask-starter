from ..db import get_db


def balance(user_id):
    """Current credit balance (never negative by construction)."""
    row = (
        get_db()
        .execute(
            "SELECT COALESCE(SUM(amount), 0) AS total "
            "FROM credit_transactions WHERE user_id = ?",
            (user_id,),
        )
        .fetchone()
    )
    return row["total"]


def history(user_id, limit=100):
    """Every credit change for one person, newest first."""
    return (
        get_db()
        .execute(
            """
        SELECT t.*, l.title AS lesson_title
          FROM credit_transactions t
          LEFT JOIN lessons l ON l.id = t.lesson_id
         WHERE t.user_id = ?
         ORDER BY t.created_at DESC, t.id DESC
         LIMIT ?
        """,
            (user_id, limit),
        )
        .fetchall()
    )


def totals(user_id):
    """Credits earned and spent, for the credits page."""
    row = (
        get_db()
        .execute(
            """
        SELECT COALESCE(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END), 0)
                   AS earned,
               COALESCE(SUM(CASE WHEN amount < 0 THEN -amount ELSE 0 END), 0)
                   AS spent
          FROM credit_transactions
         WHERE user_id = ?
        """,
            (user_id,),
        )
        .fetchone()
    )
    return {"earned": row["earned"], "spent": row["spent"]}


def grant_welcome(user_id, amount=2):
    """Give the one-time welcome credits. Returns the amount given."""
    db = get_db()
    existing = db.execute(
        "SELECT 1 FROM credit_transactions WHERE user_id = ? AND kind = 'welcome'",
        (user_id,),
    ).fetchone()
    if existing:
        return 0
    db.execute(
        """
        INSERT INTO credit_transactions (user_id, amount, kind, description)
        VALUES (?, ?, 'welcome', 'Начални кредити за нов участник')
        """,
        (user_id, amount),
    )
    db.commit()
    return amount


def grant_adjustment(user_id, amount, description):
    """Admin-only correction. Never lets the balance go below zero."""
    db = get_db()
    if amount < 0 and balance(user_id) + amount < 0:
        return False
    db.execute(
        """
        INSERT INTO credit_transactions (user_id, amount, kind, description)
        VALUES (?, ?, 'adjustment', ?)
        """,
        (user_id, amount, description.strip()),
    )
    db.commit()
    return True


def transfer_for_lesson(lesson_id, teacher_id, student_id, amount, title):
    """Pay a teacher once for a completed lesson.

    Returns True when the payment was made (or the lesson is free) and False
    when the student does not have enough credits or the lesson was already paid.
    """
    if amount <= 0:
        return True

    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute(
            "SELECT 1 FROM credit_transactions WHERE lesson_id = ? LIMIT 1",
            (lesson_id,),
        ).fetchone()
        if existing:
            db.rollback()
            return False

        row = db.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total "
            "FROM credit_transactions WHERE user_id = ?",
            (student_id,),
        ).fetchone()
        if row["total"] < amount:
            db.rollback()
            return False

        description = f"Обучение: {title}"
        db.execute(
            """
            INSERT INTO credit_transactions
                (user_id, amount, kind, lesson_id, description)
            VALUES (?, ?, 'earned', ?, ?)
            """,
            (teacher_id, amount, lesson_id, description),
        )
        db.execute(
            """
            INSERT INTO credit_transactions
                (user_id, amount, kind, lesson_id, description)
            VALUES (?, ?, 'spent', ?, ?)
            """,
            (student_id, -amount, lesson_id, description),
        )
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False


def has_payment(lesson_id):
    """Return True when a lesson already has a credit transaction."""
    row = (
        get_db()
        .execute(
            "SELECT 1 FROM credit_transactions WHERE lesson_id = ? LIMIT 1",
            (lesson_id,),
        )
        .fetchone()
    )
    return row is not None
