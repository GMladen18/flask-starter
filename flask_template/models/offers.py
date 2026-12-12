from ..db import get_db

OFFER_SELECT = """
    SELECT o.*,
           u.first_name, u.last_name, u.avatar_url, u.is_minor,
           u.verified_adult, u.bio AS owner_bio,
           c.name AS category_name, c.slug AS category_slug, c.icon AS category_icon,
           c.image_url AS category_image,
           COALESCE((SELECT AVG(r.rating) FROM reviews r
                      WHERE r.subject_id = o.user_id), 0) AS teacher_rating,
           (SELECT COUNT(*) FROM reviews r WHERE r.subject_id = o.user_id)
               AS teacher_reviews,
           (SELECT COUNT(*) FROM lessons l
             WHERE l.offer_id = o.id AND l.status = 'completed') AS completed_count
      FROM offers o
      JOIN users u ON u.id = o.user_id
      LEFT JOIN categories c ON c.id = o.category_id
"""


def _clean(data, key, fallback=""):
    return str(data.get(key, fallback)).strip()


def create(user_id, data):
    """Create an offer from form data and return its id."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO offers (
            user_id, kind, title, category_id, description, level, audience,
            duration_minutes, format, city, availability, availability_slot,
            image_url, initiative, credit_cost
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Добрич', ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            _clean(data, "kind", "teach"),
            _clean(data, "title"),
            data.get("category_id") or None,
            _clean(data, "description"),
            _clean(data, "level", "beginner"),
            _clean(data, "audience"),
            int(data.get("duration_minutes") or 60),
            _clean(data, "format", "both"),
            _clean(data, "availability"),
            _clean(data, "availability_slot", "flexible"),
            _clean(data, "image_url"),
            _clean(data, "initiative"),
            int(data.get("credit_cost") or 1),
        ),
    )
    db.commit()
    return cursor.lastrowid


def update(offer_id, data):
    """Change an offer."""
    db = get_db()
    db.execute(
        """
        UPDATE offers
           SET kind = ?, title = ?, category_id = ?, description = ?, level = ?,
               audience = ?, duration_minutes = ?, format = ?, availability = ?,
               availability_slot = ?, image_url = ?, initiative = ?,
               credit_cost = ?, updated_at = CURRENT_TIMESTAMP
         WHERE id = ?
        """,
        (
            _clean(data, "kind", "teach"),
            _clean(data, "title"),
            data.get("category_id") or None,
            _clean(data, "description"),
            _clean(data, "level", "beginner"),
            _clean(data, "audience"),
            int(data.get("duration_minutes") or 60),
            _clean(data, "format", "both"),
            _clean(data, "availability"),
            _clean(data, "availability_slot", "flexible"),
            _clean(data, "image_url"),
            _clean(data, "initiative"),
            int(data.get("credit_cost") or 1),
            offer_id,
        ),
    )
    db.commit()


def delete(offer_id):
    """Delete an offer."""
    db = get_db()
    db.execute("DELETE FROM offers WHERE id = ?", (offer_id,))
    db.commit()


def get_by_id(offer_id, viewer_id=None):
    """Return one offer with its owner and category, or None."""
    sql = OFFER_SELECT + " WHERE o.id = ?"
    params = [offer_id]
    if viewer_id:
        sql += """
            AND NOT EXISTS (
                SELECT 1 FROM blocks b
                 WHERE (b.blocker_id = ? AND b.blocked_id = o.user_id)
                    OR (b.blocker_id = o.user_id AND b.blocked_id = ?)
            )
        """
        params.extend([viewer_id, viewer_id])
    return get_db().execute(sql, params).fetchone()


def get_raw(offer_id):
    """Return an offer row without joins."""
    return get_db().execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()


def list_for_user(user_id, include_removed=True):
    """Offers written by one person."""
    sql = OFFER_SELECT + " WHERE o.user_id = ?"
    if not include_removed:
        sql += " AND o.status = 'active'"
    sql += " ORDER BY o.created_at DESC"
    return get_db().execute(sql, (user_id,)).fetchall()


def latest(limit=6):
    """Newest active offers for the home page."""
    return (
        get_db()
        .execute(
            OFFER_SELECT
            + """
        WHERE o.status = 'active' AND u.is_blocked = 0
        ORDER BY o.created_at DESC
        LIMIT ?
        """,
            (limit,),
        )
        .fetchall()
    )


def search(
    *,
    query="",
    kind="",
    category_id=None,
    format="",
    level="",
    availability_slot="",
    initiative="",
    sort="newest",
    viewer_id=None,
    limit=60,
):
    """Search active offers with the filters used on the site."""
    sql = OFFER_SELECT + " WHERE o.status = 'active' AND u.is_blocked = 0"
    params = []

    if kind in ("teach", "learn"):
        sql += " AND o.kind = ?"
        params.append(kind)
    if category_id:
        sql += " AND o.category_id = ?"
        params.append(category_id)
    if format in ("online", "in_person"):
        sql += " AND (o.format = ? OR o.format = 'both')"
        params.append(format)
    if level in ("beginner", "intermediate", "advanced"):
        sql += " AND o.level = ?"
        params.append(level)
    if availability_slot in ("weekdays", "weekends", "evenings", "flexible"):
        sql += " AND (o.availability_slot = ? OR o.availability_slot = 'flexible')"
        params.append(availability_slot)
    if initiative in ("connected", "first", "local"):
        sql += " AND o.initiative = ?"
        params.append(initiative)
    if query:
        like = f"%{query}%"
        sql += """
            AND (o.title LIKE ? OR o.description LIKE ? OR c.name LIKE ?
                 OR u.first_name LIKE ? OR u.last_name LIKE ?)
        """
        params.extend([like, like, like, like, like])
    if viewer_id:
        sql += """
            AND NOT EXISTS (
                SELECT 1 FROM blocks b
                 WHERE (b.blocker_id = ? AND b.blocked_id = o.user_id)
                    OR (b.blocker_id = o.user_id AND b.blocked_id = ?)
            )
        """
        params.extend([viewer_id, viewer_id])

    orders = {
        "newest": "o.created_at DESC, o.id DESC",
        "oldest": "o.created_at ASC, o.id ASC",
        "popular": "o.view_count DESC, o.created_at DESC",
        "rating": "teacher_rating DESC, teacher_reviews DESC, o.created_at DESC",
    }
    sql += " ORDER BY " + orders.get(sort, orders["newest"])
    sql += " LIMIT ?"
    params.append(limit)
    return get_db().execute(sql, params).fetchall()


def related(offer, limit=3):
    """Other active offers in the same category."""
    if not offer or not offer["category_id"]:
        return []
    return (
        get_db()
        .execute(
            OFFER_SELECT
            + """
        WHERE o.status = 'active' AND u.is_blocked = 0
          AND o.category_id = ? AND o.id <> ?
        ORDER BY o.created_at DESC
        LIMIT ?
        """,
            (offer["category_id"], offer["id"], limit),
        )
        .fetchall()
    )


def increment_view(offer_id):
    """Count one more look at an offer."""
    db = get_db()
    db.execute(
        "UPDATE offers SET view_count = view_count + 1 WHERE id = ?", (offer_id,)
    )
    db.commit()


def set_status(offer_id, status):
    """Change moderation status (active, pending, removed)."""
    db = get_db()
    db.execute("UPDATE offers SET status = ? WHERE id = ?", (status, offer_id))
    db.commit()


def count_active(kind=None):
    """How many active offers exist, optionally only teach or learn."""
    sql = (
        "SELECT COUNT(*) AS n FROM offers o "
        "JOIN users u ON u.id = o.user_id "
        "WHERE o.status = 'active' AND u.is_blocked = 0"
    )
    params = []
    if kind:
        sql += " AND o.kind = ?"
        params.append(kind)
    return get_db().execute(sql, params).fetchone()["n"]


def by_category_counts():
    """How many active offers each category has."""
    return (
        get_db()
        .execute(
            """
        SELECT o.category_id, COUNT(*) AS n
          FROM offers o
          JOIN users u ON u.id = o.user_id
         WHERE o.status = 'active' AND u.is_blocked = 0
           AND o.category_id IS NOT NULL
         GROUP BY o.category_id
        """
        )
        .fetchall()
    )


def admin_list():
    """Every offer, newest first, for the admin panel."""
    return get_db().execute(OFFER_SELECT + " ORDER BY o.created_at DESC").fetchall()
