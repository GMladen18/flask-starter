from flask_template.models import messages, threads


def test_thread_is_reused_and_unread_counts(app, make_user):
    first = make_user("one@example.com")
    second = make_user("two@example.com")
    with app.app_context():
        thread_id = threads.get_or_create(first, second)
        assert threads.get_or_create(second, first) == thread_id
        messages.create(thread_id, first, "Здравей!")
        assert threads.unread_total(second) == 1
        threads.mark_read(thread_id, second)
        assert threads.unread_total(second) == 0
        rows = threads.for_user(second)
        assert rows[0]["other_id"] == first
        assert rows[0]["last_body"] == "Здравей!"


def test_outsider_is_not_a_participant(app, make_user):
    first = make_user("one@example.com")
    second = make_user("two@example.com")
    outsider = make_user("three@example.com")
    with app.app_context():
        thread = threads.get_by_id(threads.get_or_create(first, second))
        assert threads.is_participant(thread, first) is True
        assert threads.is_participant(thread, outsider) is False
