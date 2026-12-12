from ..db import get_db
from . import blocks, threads, users


def can_send(sender_id, recipient_id):
    """Check the safety rules before a message or conversation can start."""
    if not sender_id or not recipient_id or sender_id == recipient_id:
        return False
    recipient = users.get_by_id(recipient_id)
    sender = users.get_by_id(sender_id)
    if not recipient or not sender or recipient["is_blocked"] or sender["is_blocked"]:
        return False
    if not recipient["allow_messages"]:
        return False
    if blocks.is_blocked(sender_id, recipient_id) or blocks.is_blocked(
        recipient_id, sender_id
    ):
        return False
    if (
        recipient["is_minor"]
        and not sender["is_minor"]
        and not sender["verified_adult"]
    ):
        return False
    return True


def create(thread_id, sender_id, body, *, is_system=False, request_id=None):
    """Save a message. Empty text is ignored. Returns the new id or None."""
    text = (body or "").strip()
    if not text:
        return None
    thread = threads.get_by_id(thread_id)
    if not thread or not threads.is_participant(thread, sender_id):
        return None
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO messages (thread_id, sender_id, body, is_system, request_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (thread_id, sender_id, text[:4000], int(bool(is_system)), request_id),
    )
    db.commit()
    threads.touch(thread_id)
    return cursor.lastrowid


def for_thread(thread_id):
    """Every message in a conversation, oldest first."""
    return (
        get_db()
        .execute(
            """
        SELECT m.*,
               u.first_name AS sender_first_name,
               u.last_name AS sender_last_name,
               u.avatar_url AS sender_avatar,
               u.is_minor AS sender_is_minor
          FROM messages m
          JOIN users u ON u.id = m.sender_id
         WHERE m.thread_id = ?
         ORDER BY m.created_at ASC, m.id ASC
        """,
            (thread_id,),
        )
        .fetchall()
    )


def count():
    """How many messages have been sent."""
    return get_db().execute("SELECT COUNT(*) AS n FROM messages").fetchone()["n"]
