from ..db import get_db
from ..slugs import unique_slug


def _group_select():
    return """
        SELECT g.*,
               c.name AS category_name, c.icon AS category_icon,
               c.slug AS category_slug, c.image_url AS category_image,
               u.first_name AS owner_first_name, u.last_name AS owner_last_name,
               (SELECT COUNT(*) FROM group_members gm
                 WHERE gm.group_id = g.id) AS member_count
          FROM interest_groups g
          LEFT JOIN categories c ON c.id = g.category_id
          JOIN users u ON u.id = g.owner_id
    """


def get_all():
    """All interest groups, with member counts."""
    return (
        get_db()
        .execute(_group_select() + " ORDER BY member_count DESC, g.created_at DESC")
        .fetchall()
    )


def get_by_id(group_id):
    """Return one group, or None."""
    return get_db().execute(_group_select() + " WHERE g.id = ?", (group_id,)).fetchone()


def get_by_slug(slug):
    """Return one group by URL name, or None."""
    return get_db().execute(_group_select() + " WHERE g.slug = ?", (slug,)).fetchone()


def create(owner_id, name, description, category_id=None, meeting_info=""):
    """Create a group with a unique URL name and return its id."""
    text = name.strip()
    existing = {row["slug"] for row in get_all()}
    slug = unique_slug(text, lambda value: value in existing)
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO interest_groups
            (name, slug, description, category_id, owner_id, meeting_info)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            text,
            slug,
            description.strip(),
            category_id or None,
            owner_id,
            meeting_info.strip(),
        ),
    )
    db.commit()
    join(cursor.lastrowid, owner_id, role="moderator")
    return cursor.lastrowid


def update(group_id, name, description, category_id=None, meeting_info=""):
    """Change a group's public information."""
    db = get_db()
    db.execute(
        """
        UPDATE interest_groups
           SET name = ?, description = ?, category_id = ?, meeting_info = ?
         WHERE id = ?
        """,
        (
            name.strip(),
            description.strip(),
            category_id or None,
            meeting_info.strip(),
            group_id,
        ),
    )
    db.commit()


def delete(group_id):
    """Delete a group and its memberships."""
    db = get_db()
    db.execute("DELETE FROM interest_groups WHERE id = ?", (group_id,))
    db.commit()


def join(group_id, user_id, role="member"):
    """Add a person to a group (idempotent)."""
    db = get_db()
    db.execute(
        """
        INSERT INTO group_members (group_id, user_id, role)
        VALUES (?, ?, ?)
        ON CONFLICT(group_id, user_id) DO NOTHING
        """,
        (group_id, user_id, role),
    )
    db.commit()


def leave(group_id, user_id):
    """Remove a person from a group."""
    db = get_db()
    db.execute(
        "DELETE FROM group_members WHERE group_id = ? AND user_id = ?",
        (group_id, user_id),
    )
    db.commit()


def is_member(group_id, user_id):
    """Return True when the person belongs to the group."""
    row = (
        get_db()
        .execute(
            "SELECT 1 FROM group_members WHERE group_id = ? AND user_id = ?",
            (group_id, user_id),
        )
        .fetchone()
    )
    return row is not None


def members(group_id):
    """All members with their profile information."""
    return (
        get_db()
        .execute(
            """
        SELECT u.*, gm.role, gm.joined_at,
               COALESCE((SELECT AVG(r.rating) FROM reviews r
                          WHERE r.subject_id = u.id), 0) AS rating
          FROM group_members gm
          JOIN users u ON u.id = gm.user_id
         WHERE gm.group_id = ?
         ORDER BY CASE gm.role WHEN 'moderator' THEN 0 ELSE 1 END,
                  u.first_name
        """,
            (group_id,),
        )
        .fetchall()
    )


def for_user(user_id):
    """Groups the person belongs to."""
    return (
        get_db()
        .execute(
            _group_select()
            + """
        JOIN group_members gm ON gm.group_id = g.id
        WHERE gm.user_id = ?
        ORDER BY g.name
        """,
            (user_id,),
        )
        .fetchall()
    )


def count():
    """How many groups exist."""
    return get_db().execute("SELECT COUNT(*) AS n FROM interest_groups").fetchone()["n"]
