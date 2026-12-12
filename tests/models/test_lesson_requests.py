from datetime import date

from flask_template.models import credits, lesson_requests, lessons, offers


def _offer(teacher_id, cost=1, initiative=""):
    return offers.create(
        teacher_id,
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
            "initiative": initiative,
            "credit_cost": cost,
        },
    )


def _request(offer_id, student_id, teacher_id, credit_cost=1):
    return lesson_requests.create(
        offer_id,
        student_id,
        teacher_id,
        {
            "message": "Здравей!",
            "proposed_date": date.today().isoformat(),
            "proposed_time": "18:00",
            "duration_minutes": 60,
            "format": "online",
            "place": "",
            "credit_cost": credit_cost,
        },
    )


def test_accept_creates_a_lesson(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        offer_id = _offer(teacher)
        request_id = _request(offer_id, student, teacher)
        lesson_id = lesson_requests.accept(request_id, teacher)
        assert lesson_id
        assert lessons.get_by_id(lesson_id)["status"] == "confirmed"
        assert lesson_requests.get_by_id(request_id)["status"] == "accepted"


def test_only_the_teacher_can_accept(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        offer_id = _offer(teacher)
        request_id = _request(offer_id, student, teacher)
        assert lesson_requests.accept(request_id, student) is None


def test_decline_and_cancel(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        first_request = _request(_offer(teacher), student, teacher)
        assert lesson_requests.decline(first_request, teacher) is True
        assert lesson_requests.get_by_id(first_request)["status"] == "declined"
        second_request = _request(_offer(teacher), student, teacher)
        assert lesson_requests.cancel(second_request, student) is True
        assert lesson_requests.get_by_id(second_request)["status"] == "cancelled"


def test_completion_pays_only_once_and_blocks_negative_balance(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        offer_id = _offer(teacher)
        request_id = _request(offer_id, student, teacher)
        lesson_id = lesson_requests.accept(request_id, teacher)
        assert lessons.complete(lesson_id, teacher) == "ok"
        assert credits.balance(teacher) == 3
        assert credits.balance(student) == 1
        assert lessons.complete(lesson_id, teacher) == "wrong_status"

        expensive_offer = _offer(teacher, cost=2)
        second_request = _request(expensive_offer, student, teacher, credit_cost=2)
        second_lesson = lesson_requests.accept(second_request, teacher)
        assert lessons.complete(second_lesson, teacher) == "no_credits"
        assert credits.balance(student) == 1


def test_free_initiative_lesson_needs_no_credits(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    with app.app_context():
        offer_id = _offer(teacher, cost=0, initiative="first")
        request_id = _request(offer_id, student, teacher, credit_cost=0)
        lesson_id = lesson_requests.accept(request_id, teacher)
        assert lessons.complete(lesson_id, teacher) == "ok"
        assert credits.balance(student) == 2
