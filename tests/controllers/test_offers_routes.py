from flask_template.models import categories, offers


def _offer_data(**changes):
    data = {
        "kind": "teach",
        "title": "Немски език за начинаещи",
        "category_id": "1",
        "description": "Спокойни уроци по немски за начинаещи. Говорим и четем.",
        "level": "beginner",
        "audience": "Възрастни",
        "duration_minutes": "60",
        "format": "online",
        "availability": "Вечер",
        "availability_slot": "evenings",
        "image_url": "",
        "initiative": "",
        "credit_cost": "1",
    }
    data.update(changes)
    return data


def test_logged_in_user_can_publish_an_offer(app, client, make_user, login):
    user_id = make_user("maria@example.com")
    with app.app_context():
        categories.create("Чужди езици", "chuzhdi-ezitsi", "🌍")
    login("maria@example.com")
    response = client.post("/offers/new", data=_offer_data(), follow_redirects=True)
    assert response.status_code == 200
    assert "Немски език за начинаещи" in response.get_data(as_text=True)
    with app.app_context():
        rows = offers.list_for_user(user_id)
        assert len(rows) == 1
        assert rows[0]["kind"] == "teach"


def test_invalid_offer_is_rejected(app, client, make_user, login):
    make_user("maria@example.com")
    with app.app_context():
        categories.create("Чужди езици", "chuzhdi-ezitsi", "🌍")
    login("maria@example.com")
    response = client.post(
        "/offers/new",
        data=_offer_data(title="а", description="кратко"),
        follow_redirects=True,
    )
    assert "поне 5 знака" in response.get_data(as_text=True)
    with app.app_context():
        assert offers.count_active() == 0


def test_only_author_can_edit_an_offer(app, client, make_user, login):
    maria = make_user("maria@example.com")
    make_user("georgi@example.com")
    with app.app_context():
        category_id = categories.create("Чужди езици", "chuzhdi-ezitsi", "🌍")
        offer_id = offers.create(
            maria,
            {
                "kind": "teach",
                "title": "Немски за начинаещи",
                "category_id": category_id,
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
    login("georgi@example.com")
    response = client.get(f"/offers/{offer_id}/edit")
    assert response.status_code == 403


def test_search_filters_offers(app, client, make_user):
    maria = make_user("maria@example.com")
    georgi = make_user("georgi@example.com")
    from flask_template.models import categories as category_model

    with app.app_context():
        languages = category_model.create("Чужди езици", "chuzhdi-ezitsi", "🌍")
        photo = category_model.create("Фотография", "fotografia", "📷")
        offers.create(
            maria,
            {
                "kind": "teach",
                "title": "Немски език",
                "category_id": languages,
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
        offers.create(
            georgi,
            {
                "kind": "teach",
                "title": "Фотография",
                "category_id": photo,
                "description": "Описание, достатъчно дълго за тестова обява.",
                "level": "beginner",
                "audience": "Всички",
                "duration_minutes": 60,
                "format": "in_person",
                "availability": "Събота",
                "availability_slot": "weekends",
                "image_url": "",
                "initiative": "",
                "credit_cost": 1,
            },
        )
    response = client.get("/skills?category=1&format=online")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Немски език</a>" in page
    assert "Фотография</a>" not in page
