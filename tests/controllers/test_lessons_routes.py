from datetime import date

from flask_template.models import credits, lesson_requests, lessons, offers


def _make_offer(teacher_id):
    return offers.create(
        teacher_id,
        {
            "kind": "teach",
            "title": "Немски за начинаещи",
            "category_id": None,
            "description": "Описание, достатъчно дълго за тестова обява.",
            "level": "beginner",
            "audience": "Всички",
            "duration_minutes": 60,
            "format": "online",
            "availability": "Вечер",
            "availability_slot": "evenings",
            "image_url": "",
            "initiative": "",
            "credit_cost": 1,
        },
    )


def test_full_lesson_flow(app, client, make_user, login):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        offer_id = _make_offer(teacher)

    login("student@example.com")
    response = client.post(
        f"/offers/{offer_id}/request",
        data={
            "proposed_date": date.today().isoformat(),
            "proposed_time": "18:00",
            "format": "online",
            "message": "Искам урок.",
            "duration_minutes": "60",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        request_row = lesson_requests.list_for_user(teacher)[0]
        request_id = request_row["id"]

    client.post("/auth/logout")
    login("teacher@example.com")
    response = client.post(
        f"/requests/{request_id}/accept", data={}, follow_redirects=True
    )
    assert "Заявката е приета" in response.get_data(as_text=True)
    with app.app_context():
        lesson = lessons.for_user(teacher)[0]
        lesson_id = lesson["id"]

    response = client.post(
        f"/lessons/{lesson_id}/complete", data={}, follow_redirects=True
    )
    assert "проведено" in response.get_data(as_text=True)
    with app.app_context():
        assert credits.balance(teacher) == 3
        assert credits.balance(student) == 1


def test_student_can_review_a_completed_lesson(app, client, make_user, login):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        offer_id = _make_offer(teacher)
        request_id = lesson_requests.create(
            offer_id,
            student,
            teacher,
            {
                "message": "",
                "proposed_date": date.today().isoformat(),
                "proposed_time": "18:00",
                "duration_minutes": 60,
                "format": "online",
                "place": "",
                "credit_cost": 1,
            },
        )
        lesson_id = lesson_requests.accept(request_id, teacher)
        assert lessons.complete(lesson_id, teacher) == "ok"
    login("student@example.com")
    response = client.post(
        f"/lessons/{lesson_id}/review",
        data={"rating": "5", "comment": "Много добро обучение."},
        follow_redirects=True,
    )
    assert "Благодарим за отзива" in response.get_data(as_text=True)


def test_non_participant_cannot_open_a_lesson(app, client, make_user, login):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    make_user("outsider@example.com")
    with app.app_context():
        offer_id = _make_offer(teacher)
        request_id = lesson_requests.create(
            offer_id,
            student,
            teacher,
            {
                "message": "",
                "proposed_date": date.today().isoformat(),
                "proposed_time": "18:00",
                "duration_minutes": 60,
                "format": "online",
                "place": "",
                "credit_cost": 1,
            },
        )
        lesson_id = lesson_requests.accept(request_id, teacher)
    login("outsider@example.com")
    assert client.get(f"/lessons/{lesson_id}").status_code == 403
