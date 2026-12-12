from ..db import get_db


def _pair(user_a, user_b):
    return (user_a, user_b) if user_a < user_b else (user_b, user_a)


def get_or_create(user_a, user_b):
    """Find the conversation between two people or create it."""
    if user_a == user_b:
        return None
    low, high = _pair(user_a, user_b)
    db = get_db()
    row = db.execute(
        "SELECT id FROM message_threads WHERE user_a_id = ? AND user_b_id = ?",
        (low, high),
    ).fetchone()
    if row:
        return row["id"]
    cursor = db.execute(
        "INSERT INTO message_threads (user_a_id, user_b_id) VALUES (?, ?)",
        (low, high),
    )
    db.commit()
    return cursor.lastrowid


def get_by_id(thread_id):
    """Return a conversation, or None."""
    return (
        get_db()
        .execute("SELECT * FROM message_threads WHERE id = ?", (thread_id,))
        .fetchone()
    )


def is_participant(thread, user_id):
    """Return True when the user is in the conversation."""
    return bool(thread and user_id in (thread["user_a_id"], thread["user_b_id"]))


def other_user_id(thread, user_id):
    """The id of the other person in the conversation."""
    if not thread:
        return None
    return (
        thread["user_b_id"] if thread["user_a_id"] == user_id else thread["user_a_id"]
    )


def for_user(user_id):
    """Conversations with the other person, last message and unread count."""
    return (
        get_db()
        .execute(
            """
        SELECT t.*,
               u.id AS other_id,
               u.first_name AS other_first_name,
               u.last_name AS other_last_name,
               u.avatar_url AS other_avatar,
               u.is_minor AS other_is_minor,
               (SELECT m.body FROM messages m
                 WHERE m.thread_id = t.id ORDER BY m.id DESC LIMIT 1) AS last_body,
               (SELECT m.created_at FROM messages m
                 WHERE m.thread_id = t.id ORDER BY m.id DESC LIMIT 1) AS last_at,
               (SELECT COUNT(*) FROM messages m
                 WHERE m.thread_id = t.id
                   AND m.sender_id <> ?
                   AND m.created_at > COALESCE(
                       (SELECT tr.last_read_at FROM thread_reads tr
                         WHERE tr.thread_id = t.id AND tr.user_id = ?),
                       '1970-01-01'
                   )) AS unread
          FROM message_threads t
          JOIN users u
            ON u.id = CASE WHEN t.user_a_id = ? THEN t.user_b_id ELSE t.user_a_id END
         WHERE t.user_a_id = ? OR t.user_b_id = ?
         ORDER BY t.updated_at DESC
        """,
            (user_id, user_id, user_id, user_id, user_id),
        )
        .fetchall()
    )


def mark_read(thread_id, user_id):
    """Remember that the person has seen the conversation up to now."""
    db = get_db()
    db.execute(
        """
        INSERT INTO thread_reads (thread_id, user_id, last_read_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(thread_id, user_id)
        DO UPDATE SET last_read_at = CURRENT_TIMESTAMP
        """,
        (thread_id, user_id),
    )
    db.commit()


def touch(thread_id):
    """Put a conversation at the top after a new message."""
    db = get_db()
    db.execute(
        "UPDATE message_threads SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (thread_id,),
    )
    db.commit()


def unread_total(user_id):
    """How many unread messages the person has across all conversations."""
    row = (
        get_db()
        .execute(
            """
        SELECT COUNT(*) AS n
          FROM messages m
          JOIN message_threads t ON t.id = m.thread_id
         WHERE (t.user_a_id = ? OR t.user_b_id = ?)
           AND m.sender_id <> ?
           AND m.created_at > COALESCE(
               (SELECT tr.last_read_at FROM thread_reads tr
                 WHERE tr.thread_id = t.id AND tr.user_id = ?),
               '1970-01-01'
           )
        """,
            (user_id, user_id, user_id, user_id),
        )
        .fetchone()
    )
    return row["n"]
