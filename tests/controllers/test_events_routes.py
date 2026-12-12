from datetime import date, timedelta

from flask_template.models import events


def _event_data(**changes):
    data = {
        "title": "Безплатна фотографска работилница",
        "description": "Публична работилница с практическа част в парка.",
        "category_id": "",
        "initiative": "local",
        "event_date": (date.today() + timedelta(days=30)).isoformat(),
        "start_time": "10:00",
        "end_time": "12:00",
        "venue_type": "library",
        "venue_name": "Регионална библиотека „Дора Габе“",
        "capacity": "15",
    }
    data.update(changes)
    return data


def test_logged_in_user_can_create_an_event(app, client, make_user, login):
    make_user("organizer@example.com")
    login("organizer@example.com")
    response = client.post("/events/new", data=_event_data(), follow_redirects=True)
    assert response.status_code == 200
    assert "Безплатна фотографска работилница" in response.get_data(as_text=True)
    with app.app_context():
        assert events.count_upcoming() == 1


def test_event_in_the_past_is_rejected(app, client, make_user, login):
    make_user("organizer@example.com")
    login("organizer@example.com")
    response = client.post(
        "/events/new",
        data=_event_data(event_date=(date.today() - timedelta(days=2)).isoformat()),
        follow_redirects=True,
    )
    assert "бъдеща дата" in response.get_data(as_text=True)
    with app.app_context():
        assert events.count_upcoming() == 0


def test_person_can_register_and_cancel(app, client, make_user, login):
    organizer = make_user("organizer@example.com")
    make_user("person@example.com")
    with app.app_context():
        event_id = events.create(
            organizer,
            {
                "title": "Тестова работилница",
                "description": "Публична работилница с практическа част в парка.",
                "category_id": None,
                "group_id": None,
                "initiative": "local",
                "event_date": (date.today() + timedelta(days=30)).isoformat(),
                "start_time": "10:00",
                "end_time": "12:00",
                "venue_type": "library",
                "venue_name": "Регионална библиотека, Добрич",
                "capacity": 10,
                "is_free": True,
            },
        )
    login("person@example.com")
    response = client.post(
        f"/events/{event_id}/register", data={}, follow_redirects=True
    )
    assert "Местото е запазено" in response.get_data(as_text=True)
    response = client.post(
        f"/events/{event_id}/unregister", data={}, follow_redirects=True
    )
    assert "Записването е отменено" in response.get_data(as_text=True)


def test_only_organizer_can_edit_event(app, client, make_user, login):
    organizer = make_user("organizer@example.com")
    make_user("other@example.com")
    with app.app_context():
        event_id = events.create(
            organizer,
            {
                "title": "Тестова работилница",
                "description": "Публична работилница с практическа част в парка.",
                "category_id": None,
                "group_id": None,
                "initiative": "local",
                "event_date": (date.today() + timedelta(days=30)).isoformat(),
                "start_time": "10:00",
                "end_time": "12:00",
                "venue_type": "library",
                "venue_name": "Регионална библиотека, Добрич",
                "capacity": 10,
                "is_free": True,
            },
        )
    login("other@example.com")
    assert client.get(f"/events/{event_id}/edit").status_code == 403
