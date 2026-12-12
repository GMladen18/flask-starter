from ..db import get_db

PROFILE_SELECT = """
    SELECT u.*,
           COALESCE((SELECT AVG(r.rating) FROM reviews r WHERE r.subject_id = u.id), 0)
               AS rating,
           (SELECT COUNT(*) FROM reviews r WHERE r.subject_id = u.id) AS review_count,
           (SELECT COUNT(*) FROM lessons l
             WHERE l.teacher_id = u.id AND l.status = 'completed') AS lessons_taught,
           (SELECT COUNT(*) FROM lessons l
             WHERE l.student_id = u.id AND l.status = 'completed') AS lessons_learned
      FROM users u
"""


def _profile(row):
    return row


def get_by_id(user_id):
    """Return one user with rating and lesson counts, or None."""
    return get_db().execute(PROFILE_SELECT + " WHERE u.id = ?", (user_id,)).fetchone()


def get_by_email(email):
    """Return the raw user row for a login email, or None."""
    return (
        get_db()
        .execute("SELECT * FROM users WHERE email = ? COLLATE NOCASE", (email.strip(),))
        .fetchone()
    )


def create(
    first_name,
    last_name,
    email,
    password_hash,
    *,
    avatar_url="",
    bio="",
    interests="",
    preferred_format="both",
    availability="",
    availability_slot="flexible",
    birth_year=None,
    guardian_consent=False,
):
    """Create a user and return the new id. Returns None for a duplicate email."""
    db = get_db()
    is_minor = 1 if birth_year and _age(birth_year) < 18 else 0
    try:
        cursor = db.execute(
            """
            INSERT INTO users (
                first_name, last_name, email, password_hash, avatar_url, city,
                bio, interests, preferred_format, availability,
                availability_slot, birth_year, is_minor, guardian_consent
            ) VALUES (?, ?, ?, ?, ?, 'Добрич', ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                first_name.strip(),
                last_name.strip(),
                email.strip().lower(),
                password_hash,
                avatar_url.strip(),
                bio.strip(),
                interests.strip(),
                preferred_format,
                availability.strip(),
                availability_slot,
                birth_year,
                is_minor,
                int(bool(guardian_consent)),
            ),
        )
        db.commit()
    except Exception:
        db.rollback()
        return None
    return cursor.lastrowid


def update_profile(
    user_id,
    *,
    first_name,
    last_name,
    avatar_url,
    bio,
    interests,
    preferred_format,
    availability,
    availability_slot,
    birth_year,
):
    """Update the public part of a profile."""
    db = get_db()
    is_minor = 1 if birth_year and _age(birth_year) < 18 else 0
    db.execute(
        """
        UPDATE users
           SET first_name = ?, last_name = ?, avatar_url = ?, bio = ?,
               interests = ?, preferred_format = ?, availability = ?,
               availability_slot = ?, birth_year = ?, is_minor = ?
         WHERE id = ?
        """,
        (
            first_name.strip(),
            last_name.strip(),
            avatar_url.strip(),
            bio.strip(),
            interests.strip(),
            preferred_format,
            availability.strip(),
            availability_slot,
            birth_year,
            is_minor,
            user_id,
        ),
    )
    db.commit()


def update_settings(
    user_id,
    *,
    profile_public,
    show_availability,
    allow_messages,
    simple_mode,
    text_size,
):
    """Save privacy and accessibility preferences."""
    db = get_db()
    db.execute(
        """
        UPDATE users
           SET profile_public = ?, show_availability = ?, allow_messages = ?,
               simple_mode = ?, text_size = ?
         WHERE id = ?
        """,
        (
            int(bool(profile_public)),
            int(bool(show_availability)),
            int(bool(allow_messages)),
            int(bool(simple_mode)),
            text_size,
            user_id,
        ),
    )
    db.commit()


def set_simple_mode(user_id, value):
    """Remember the simplified interface choice for one account."""
    db = get_db()
    db.execute(
        "UPDATE users SET simple_mode = ? WHERE id = ?",
        (int(bool(value)), user_id),
    )
    db.commit()


def set_text_size(user_id, value):
    """Remember the text size choice for one account."""
    if value not in ("normal", "large", "xlarge"):
        return
    db = get_db()
    db.execute("UPDATE users SET text_size = ? WHERE id = ?", (value, user_id))
    db.commit()


def update_password(user_id, password_hash):
    """Replace a user's password hash."""
    db = get_db()
    db.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id)
    )
    db.commit()


def delete(user_id):
    """Delete a user and everything that belongs to them."""
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()


def list_all():
    """Return every user, newest first (admin page)."""
    return get_db().execute(PROFILE_SELECT + " ORDER BY u.created_at DESC").fetchall()


def list_people(exclude_id=None, query="", preferred_format=""):
    """Return people for matching or a simple directory."""
    sql = PROFILE_SELECT + " WHERE u.is_blocked = 0"
    params = []
    if exclude_id:
        sql += " AND u.id <> ?"
        params.append(exclude_id)
    if query:
        sql += " AND (u.first_name LIKE ? OR u.last_name LIKE ? OR u.interests LIKE ?)"
        like = f"%{query}%"
        params.extend([like, like, like])
    if preferred_format in ("online", "in_person", "both"):
        sql += " AND u.preferred_format = ?"
        params.append(preferred_format)
    sql += " ORDER BY rating DESC, u.created_at DESC"
    return get_db().execute(sql, params).fetchall()


def count():
    """How many registered people there are."""
    row = get_db().execute("SELECT COUNT(*) AS n FROM users").fetchone()
    return row["n"]


def set_admin(user_id, value):
    """Give or remove administrator rights."""
    db = get_db()
    db.execute(
        "UPDATE users SET is_admin = ? WHERE id = ?", (int(bool(value)), user_id)
    )
    db.commit()


def set_blocked(user_id, value):
    """Block or unblock an account (admins only)."""
    db = get_db()
    db.execute(
        "UPDATE users SET is_blocked = ? WHERE id = ?", (int(bool(value)), user_id)
    )
    db.commit()


def set_verified_adult(user_id, value):
    """Mark a volunteer as a checked adult for in-person meetings with minors."""
    db = get_db()
    db.execute(
        "UPDATE users SET verified_adult = ? WHERE id = ?",
        (int(bool(value)), user_id),
    )
    db.commit()


def is_minor(user_id):
    """Return True when the account belongs to a person under 18."""
    row = (
        get_db()
        .execute("SELECT is_minor FROM users WHERE id = ?", (user_id,))
        .fetchone()
    )
    return bool(row and row["is_minor"])


def _age(birth_year):
    """Conservative age when only the birth year is known.

    We assume the birthday may not have happened yet this year, so a person
    who turns 18 this year is still treated as a minor while the year lasts.
    """
    from datetime import date

    return date.today().year - int(birth_year) - 1
