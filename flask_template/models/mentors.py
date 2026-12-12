from ..db import get_db

MENTOR_SELECT = """
    SELECT m.*,
           u.first_name, u.last_name, u.avatar_url, u.is_minor, u.bio,
           u.preferred_format, u.availability, u.verified_adult,
           COALESCE((SELECT AVG(r.rating) FROM reviews r
                      WHERE r.subject_id = u.id), 0) AS rating,
           (SELECT COUNT(*) FROM reviews r WHERE r.subject_id = u.id)
               AS review_count
      FROM mentor_profiles m
      JOIN users u ON u.id = m.user_id
"""


def get_by_user(user_id):
    """Return one person's mentor profile, or None."""
    return (
        get_db().execute(MENTOR_SELECT + " WHERE m.user_id = ?", (user_id,)).fetchone()
    )


def upsert(user_id, headline, experience, specialization, qualifications, availability):
    """Create or update a mentor profile."""
    db = get_db()
    db.execute(
        """
        INSERT INTO mentor_profiles (
            user_id, headline, experience, specialization, qualifications,
            availability
        )
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            headline = excluded.headline,
            experience = excluded.experience,
            specialization = excluded.specialization,
            qualifications = excluded.qualifications,
            availability = excluded.availability
        """,
        (
            user_id,
            headline.strip(),
            experience.strip(),
            specialization.strip(),
            qualifications.strip(),
            availability.strip(),
        ),
    )
    db.commit()


def list_mentors(verified_only=True):
    """Mentor profiles, with the verified ones first."""
    sql = MENTOR_SELECT
    if verified_only:
        sql += " WHERE m.is_verified = 1"
    sql += " ORDER BY m.is_verified DESC, rating DESC, m.created_at DESC"
    return get_db().execute(sql).fetchall()


def set_verified(user_id, value):
    """Admin check that a mentor's experience is confirmed."""
    db = get_db()
    db.execute(
        "UPDATE mentor_profiles SET is_verified = ? WHERE user_id = ?",
        (int(bool(value)), user_id),
    )
    db.commit()


def delete(user_id):
    """Remove a mentor profile."""
    db = get_db()
    db.execute("DELETE FROM mentor_profiles WHERE user_id = ?", (user_id,))
    db.commit()


def count(verified_only=True):
    """How many mentors are listed."""
    sql = "SELECT COUNT(*) AS n FROM mentor_profiles"
    if verified_only:
        sql += " WHERE is_verified = 1"
    return get_db().execute(sql).fetchone()["n"]
