from flask_template.models import messages, threads


def test_create_and_list_messages(app, make_user):
    first = make_user("one@obmeni.bg", first_name="Мария")
    second = make_user("two@obmeni.bg", first_name="Георги")
    with app.app_context():
        thread_id = threads.get_or_create(first, second)
        message_id = messages.create(thread_id, first, "Здравей!")
        rows = messages.for_thread(thread_id)
        assert message_id
        assert [row["body"] for row in rows] == ["Здравей!"]


def test_empty_message_is_ignored(app, make_user):
    first = make_user("one@obmeni.bg")
    second = make_user("two@obmeni.bg")
    with app.app_context():
        thread_id = threads.get_or_create(first, second)
        assert messages.create(thread_id, first, "   ") is None


def test_cannot_send_to_yourself(app, make_user):
    user_id = make_user("one@obmeni.bg")
    with app.app_context():
        assert messages.can_send(user_id, user_id) is False


def test_unverified_adult_cannot_write_to_a_minor(app, make_user):
    adult = make_user("adult@obmeni.bg", birth_year=1985)
    minor = make_user("minor@obmeni.bg", birth_year=2010)
    trusted = make_user("trusted@obmeni.bg", birth_year=1980, verified_adult=True)
    with app.app_context():
        assert messages.can_send(adult, minor) is False
        assert messages.can_send(trusted, minor) is True
        assert messages.can_send(minor, adult) is True
