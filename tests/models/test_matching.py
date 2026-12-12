from flask_template.models import categories, matching, offers


def _offer(user_id, category_id, kind, title):
    return offers.create(
        user_id,
        {
            "kind": kind,
            "title": title,
            "category_id": category_id,
            "description": "Описание, достатъчно дълго за тестова обява.",
            "level": "beginner",
            "audience": "Всички",
            "duration_minutes": 60,
            "format": "both",
            "availability": "Вечер",
            "availability_slot": "evenings",
            "image_url": "",
            "initiative": "",
            "credit_cost": 1,
        },
    )


def test_finds_two_way_skill_exchange(app, make_user):
    maria = make_user(
        "maria@example.com",
        first_name="Мария",
        last_name="Иванова",
        birth_year=1987,
    )
    georgi = make_user(
        "georgi@example.com",
        first_name="Георги",
        last_name="Петров",
        birth_year=1991,
    )
    with app.app_context():
        languages = categories.create("Чужди езици", "chuzhdi-ezitsi", "🌍")
        photo = categories.create("Фотография", "fotografia", "📷")
        _offer(maria, languages, "teach", "Немски език за начинаещи")
        _offer(maria, photo, "learn", "Искам да уча фотография")
        _offer(georgi, photo, "teach", "Фотография за начинаещи")
        _offer(georgi, languages, "learn", "Искам да уча немски")

    with app.app_context():
        results = matching.for_user(maria)
        assert results
        assert results[0]["user"]["id"] == georgi
        assert results[0]["score"] >= 45
        reasons = " ".join(results[0]["reasons"])
        assert "двупосочен" in reasons


def test_no_offers_means_no_strong_matches(app, make_user):
    first = make_user("one@example.com")
    make_user("two@example.com")
    with app.app_context():
        assert matching.for_user(first) == []
