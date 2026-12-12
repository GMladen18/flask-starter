from flask_template.models import categories, offers


def _data(**changes):
    data = {
        "kind": "teach",
        "title": "Немски език за начинаещи",
        "category_id": None,
        "description": "Спокойни уроци по немски за начинаещи. Говорим и четем.",
        "level": "beginner",
        "audience": "Възрастни",
        "duration_minutes": 60,
        "format": "online",
        "availability": "Вечер",
        "availability_slot": "evenings",
        "image_url": "",
        "initiative": "",
        "credit_cost": 1,
    }
    data.update(changes)
    return data


def test_create_and_search_offer(app, make_user):
    user_id = make_user()
    with app.app_context():
        category_id = categories.create("Чужди езици", "chuzhdi-ezitsi", "🌍")
        offer_id = offers.create(user_id, _data(category_id=category_id))
        found = offers.get_by_id(offer_id)
        assert found["title"] == "Немски език за начинаещи"
        assert found["category_name"] == "Чужди езици"
        results = offers.search(query="немски", kind="teach")
        assert [row["id"] for row in results] == [offer_id]


def test_search_without_matches_returns_empty(app, make_user):
    user_id = make_user()
    with app.app_context():
        offers.create(user_id, _data())
        assert offers.search(query="програмиране") == []


def test_update_and_hide_offer(app, make_user):
    user_id = make_user()
    with app.app_context():
        offer_id = offers.create(user_id, _data())
        offers.update(
            offer_id,
            _data(title="Немски за работа", format="in_person", credit_cost=2),
        )
        changed = offers.get_by_id(offer_id)
        assert changed["title"] == "Немски за работа"
        assert changed["format"] == "in_person"
        offers.set_status(offer_id, "removed")
        assert offers.get_by_id(offer_id)["status"] == "removed"
        assert offers.search(query="Немски") == []
