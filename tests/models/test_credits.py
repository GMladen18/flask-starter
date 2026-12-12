from flask_template.models import credits, lesson_requests, offers


def _lesson(app, teacher_id, student_id):
    with app.app_context():
        offer_id = offers.create(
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
                "proposed_date": "2099-01-10",
                "proposed_time": "18:00",
                "duration_minutes": 60,
                "format": "online",
                "place": "",
                "credit_cost": 1,
            },
        )
        return lesson_requests.accept(request_id, teacher_id)


def test_welcome_credits_are_given_once(app, make_user):
    user_id = make_user()
    with app.app_context():
        assert credits.balance(user_id) == 2
        assert credits.grant_welcome(user_id) == 0
        assert credits.balance(user_id) == 2


def test_lesson_payment_happens_once(app, make_user):
    teacher = make_user("teacher@example.com")
    student = make_user("student@example.com")
    lesson_id = _lesson(app, teacher, student)
    with app.app_context():
        assert credits.transfer_for_lesson(
            lesson_id, teacher, student, 1, "Тестово обучение"
        )
        assert credits.balance(teacher) == 3
        assert credits.balance(student) == 1
        assert not credits.transfer_for_lesson(
            lesson_id, teacher, student, 1, "Тестово обучение"
        )
        assert credits.balance(teacher) == 3
        assert credits.balance(student) == 1


def test_balance_never_becomes_negative(app, make_user):
    user_id = make_user()
    with app.app_context():
        assert credits.grant_adjustment(user_id, -5, "Тест") is False
        assert credits.balance(user_id) == 2
        assert credits.grant_adjustment(user_id, -2, "Тест") is True
        assert credits.balance(user_id) == 0
