from datetime import date

from flask_template.models import lesson_requests, lessons, offers, reviews


def _completed_lesson(app, teacher_id, student_id):
    with app.app_context():
        offer_id = offers.create(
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
        request_id = lesson_requests.create(
            offer_id,
            student_id,
            teacher_id,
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
        lesson_id = lesson_requests.accept(request_id, teacher_id)
        assert lessons.complete(lesson_id, teacher_id) == "ok"
        return lesson_id


def test_only_participants_review_a_completed_lesson(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    outsider = make_user("outsider@example.com")
    lesson_id = _completed_lesson(app, teacher, student)
    with app.app_context():
        review_id = reviews.create(lesson_id, student, 5, "Много полезно.")
        assert review_id
        assert reviews.create(lesson_id, outsider, 5, "Не участвах.") is None
        assert reviews.create(lesson_id, student, 4, "Втори отзив.") is None
        rows = reviews.for_user(teacher)
        assert rows[0]["rating"] == 5


def test_review_is_not_allowed_before_completion(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        offer_id = offers.create(
            teacher,
            {
                "kind": "teach",
                "title": "Тестово обучение",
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
        assert reviews.create(lesson_id, student, 5, "Още не е проведено.") is None
