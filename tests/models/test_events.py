from datetime import date, timedelta

from flask_template.models import events


def _event(organizer_id, day, capacity=1):
    return events.create(
        organizer_id,
        {
            "title": "Тестова работилница",
            "description": "Описание на тестовата работилница в публично място.",
            "category_id": None,
            "group_id": None,
            "initiative": "local",
            "event_date": day,
            "start_time": "18:00",
            "end_time": "19:30",
            "venue_type": "library",
            "venue_name": "Регионална библиотека, Добрич",
            "capacity": capacity,
            "is_free": True,
        },
    )


def test_register_and_cancel_event(app, make_user):
    organizer = make_user("organizer@example.com")
    person = make_user("person@example.com")
    day = (date.today() + timedelta(days=30)).isoformat()
    with app.app_context():
        event_id = _event(organizer, day)
        assert events.register(event_id, person) == "ok"
        assert events.register(event_id, person) == "already"
        assert events.get_by_id(event_id)["registered_count"] == 1
        assert events.unregister(event_id, person) is True
        assert events.get_by_id(event_id)["registered_count"] == 0


def test_event_capacity_is_enforced(app, make_user):
    organizer = make_user("organizer@example.com")
    first = make_user("first@example.com")
    second = make_user("second@example.com")
    day = (date.today() + timedelta(days=30)).isoformat()
    with app.app_context():
        event_id = _event(organizer, day, capacity=1)
        assert events.register(event_id, first) == "ok"
        assert events.register(event_id, second) == "full"


def test_cannot_register_for_a_past_event(app, make_user):
    organizer = make_user("organizer@example.com")
    person = make_user("person@example.com")
    day = (date.today() - timedelta(days=1)).isoformat()
    with app.app_context():
        event_id = _event(organizer, day)
        assert events.register(event_id, person) == "past"
