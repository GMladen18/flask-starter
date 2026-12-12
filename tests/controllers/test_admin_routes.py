from flask_template.models import categories, offers, users


def test_non_admin_cannot_open_any_admin_page(app, client, make_user, login):
    make_user("maria@example.com")
    login("maria@example.com")
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith("/admin/") or "GET" not in rule.methods:
            continue
        if rule.arguments:
            continue
        assert client.get(rule.rule).status_code == 403, rule.rule


def test_admin_can_hide_an_offer(app, client, make_user, login):
    admin = make_user("admin@example.com", admin=True)
    author = make_user("maria@example.com")
    with app.app_context():
        category_id = categories.create("Чужди езици", "chuzhdi-ezitsi", "🌍")
        offer_id = offers.create(
            author,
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
    login("admin@example.com")
    assert admin
    response = client.post(
        f"/admin/offers/{offer_id}/status",
        data={"status": "removed"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        assert offers.get_raw(offer_id)["status"] == "removed"


def test_admin_can_block_a_user(app, client, make_user, login):
    make_user("admin@example.com", admin=True)
    target = make_user("maria@example.com")
    login("admin@example.com")
    response = client.post(
        f"/admin/users/{target}/block", data={}, follow_redirects=True
    )
    assert response.status_code == 200
    with app.app_context():
        assert users.get_by_id(target)["is_blocked"] == 1


def test_admin_can_create_a_category(app, client, make_user, login):
    make_user("admin@example.com", admin=True)
    login("admin@example.com")
    response = client.post(
        "/admin/categories",
        data={"name": "Нова категория", "icon": "★", "description": "Тест"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        assert any(row["name"] == "Нова категория" for row in categories.get_all())
