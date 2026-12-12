from werkzeug.security import generate_password_hash

from flask_template.models import users


def test_create_and_find_user(app):
    with app.app_context():
        user_id = users.create(
            "Мария",
            "Иванова",
            "maria@example.com",
            generate_password_hash("Test1234!"),
            interests="езици, фотография",
        )
        found = users.get_by_id(user_id)
        assert found["first_name"] == "Мария"
        assert found["city"] == "Добрич"
        assert users.get_by_email("MARIA@example.com")["id"] == user_id


def test_duplicate_email_is_rejected(app):
    with app.app_context():
        password = generate_password_hash("Test1234!")
        assert users.create("Едно", "Име", "same@example.com", password)
        assert users.create("Друго", "Име", "same@example.com", password) is None


def test_update_settings_and_block(app, make_user):
    first = make_user("one@example.com")
    second = make_user("two@example.com")
    with app.app_context():
        users.update_settings(
            first,
            profile_public=False,
            show_availability=False,
            allow_messages=False,
            simple_mode=True,
            text_size="large",
        )
        row = users.get_by_id(first)
        assert row["profile_public"] == 0
        assert row["text_size"] == "large"
        users.set_blocked(second, True)
        assert users.get_by_id(second)["is_blocked"] == 1


def test_minor_is_detected_from_birth_year(app):
    with app.app_context():
        user_id = users.create(
            "Нина",
            "Димитрова",
            "nina@example.com",
            generate_password_hash("Test1234!"),
            birth_year=2010,
            guardian_consent=True,
        )
        assert users.get_by_id(user_id)["is_minor"] == 1
        assert users.is_minor(user_id) is True
