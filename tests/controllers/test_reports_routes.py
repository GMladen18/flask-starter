from flask_template.models import offers, reports, users


def test_user_can_report_an_offer(app, client, make_user, login):
    author = make_user("author@example.com")
    make_user("reporter@example.com")
    with app.app_context():
        offer_id = offers.create(
            author,
            {
                "kind": "teach",
                "title": "Тестова обява",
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
    login("reporter@example.com")
    response = client.post(f"/offers/{offer_id}/report", data={}, follow_redirects=True)
    assert "Избери причина" in response.get_data(as_text=True)
    with app.app_context():
        assert reports.count_open() == 0

    response = client.post(
        f"/offers/{offer_id}/report",
        data={"reason": "spam", "details": "Това е тестов доклад."},
        follow_redirects=True,
    )
    assert "Докладът е изпратен" in response.get_data(as_text=True)
    with app.app_context():
        assert reports.count_open() == 1


def test_admin_can_resolve_a_report(app, client, make_user, login):
    author = make_user("author@example.com")
    make_user("admin@example.com", admin=True)
    with app.app_context():
        report_id = reports.create(
            author,
            "other",
            "Тестов доклад.",
            reported_user_id=author,
        )
    login("admin@example.com")
    response = client.post(
        f"/admin/reports/{report_id}/status",
        data={"status": "resolved"},
        follow_redirects=True,
    )
    assert "Докладът е обработен" in response.get_data(as_text=True)
    with app.app_context():
        assert reports.get_by_id(report_id)["status"] == "resolved"


def test_blocked_user_is_hidden_from_public_profile(app, client, make_user):
    target = make_user("blocked@example.com")
    with app.app_context():
        users.set_blocked(target, True)
    assert client.get(f"/people/{target}").status_code == 404
