from ..db import get_db


def get_all(active_only=False):
    """Return every category in display order."""
    sql = "SELECT * FROM categories"
    if active_only:
        sql += " WHERE is_active = 1"
    sql += " ORDER BY sort_order, name"
    return get_db().execute(sql).fetchall()


def get_by_id(category_id):
    """Return one category, or None."""
    return (
        get_db()
        .execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        .fetchone()
    )


def get_by_slug(slug):
    """Return one category by its URL name, or None."""
    return (
        get_db().execute("SELECT * FROM categories WHERE slug = ?", (slug,)).fetchone()
    )


def create(name, slug, icon="✦", description="", sort_order=0, image_url=""):
    """Create a category and return its id."""
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO categories (name, slug, icon, description, image_url, sort_order)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            name.strip(),
            slug.strip(),
            icon.strip() or "✦",
            description.strip(),
            image_url.strip(),
            sort_order,
        ),
    )
    db.commit()
    return cursor.lastrowid


def update(
    category_id,
    name,
    slug,
    icon,
    description,
    sort_order,
    is_active=True,
    image_url="",
):
    """Change a category."""
    db = get_db()
    db.execute(
        """
        UPDATE categories
           SET name = ?, slug = ?, icon = ?, description = ?, image_url = ?,
               sort_order = ?, is_active = ?
         WHERE id = ?
        """,
        (
            name.strip(),
            slug.strip(),
            icon.strip() or "✦",
            description.strip(),
            image_url.strip(),
            sort_order,
            int(bool(is_active)),
            category_id,
        ),
    )
    db.commit()


def delete(category_id):
    """Delete a category. Offers keep working without a category."""
    db = get_db()
    db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
    db.commit()


def with_counts():
    """Categories with how many active offers each one has."""
    return (
        get_db()
        .execute(
            """
        SELECT c.*,
               (SELECT COUNT(*) FROM offers o
                 WHERE o.category_id = c.id AND o.status = 'active') AS offer_count
          FROM categories c
         WHERE c.is_active = 1
         ORDER BY c.sort_order, c.name
        """
        )
        .fetchall()
    )


def count():
    """How many active categories exist."""
    row = (
        get_db()
        .execute("SELECT COUNT(*) AS n FROM categories WHERE is_active = 1")
        .fetchone()
    )
    return row["n"]
