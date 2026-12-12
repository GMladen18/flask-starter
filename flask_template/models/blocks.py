from ..db import get_db


def is_blocked(blocker_id, blocked_id):
    """Return True if one person has blocked another."""
    row = (
        get_db()
        .execute(
            "SELECT 1 FROM blocks WHERE blocker_id = ? AND blocked_id = ?",
            (blocker_id, blocked_id),
        )
        .fetchone()
    )
    return row is not None


def block(blocker_id, blocked_id):
    """Block another person. Blocking yourself is ignored."""
    if not blocker_id or not blocked_id or blocker_id == blocked_id:
        return
    db = get_db()
    db.execute(
        "INSERT OR IGNORE INTO blocks (blocker_id, blocked_id) VALUES (?, ?)",
        (blocker_id, blocked_id),
    )
    db.commit()


def unblock(blocker_id, blocked_id):
    """Remove a block."""
    db = get_db()
    db.execute(
        "DELETE FROM blocks WHERE blocker_id = ? AND blocked_id = ?",
        (blocker_id, blocked_id),
    )
    db.commit()


def blocked_ids(user_id):
    """Every id the person has blocked, as a set."""
    rows = (
        get_db()
        .execute("SELECT blocked_id FROM blocks WHERE blocker_id = ?", (user_id,))
        .fetchall()
    )
    return {row["blocked_id"] for row in rows}


def blocked_by_ids(user_id):
    """Every id that has blocked the person, as a set."""
    rows = (
        get_db()
        .execute("SELECT blocker_id FROM blocks WHERE blocked_id = ?", (user_id,))
        .fetchall()
    )
    return {row["blocker_id"] for row in rows}


def list_blocked(user_id):
    """Blocked people, for the settings page."""
    return (
        get_db()
        .execute(
            """
        SELECT u.*
          FROM blocks b
          JOIN users u ON u.id = b.blocked_id
         WHERE b.blocker_id = ?
         ORDER BY b.created_at DESC
        """,
            (user_id,),
        )
        .fetchall()
    )
