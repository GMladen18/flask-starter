from flask_template.models import offers


def test_offer_title_is_html_escaped(app, client, make_user, login):
    user_id = make_user("author@example.com")
    with app.app_context():
        offer_id = offers.create(
            user_id,
            {
                "kind": "teach",
                "title": '<script>alert("xss")</script>',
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
    login("author@example.com")
    page = client.get(f"/offers/{offer_id}").get_data(as_text=True)
    assert '<script>alert("xss")</script>' not in page
    assert "&lt;script&gt;" in page


def test_search_does_not_break_on_sql_injection(client):
    response = client.get("/skills?q=%27%20OR%201%3D1%20--")
    assert response.status_code == 200
    assert "Не намерихме" in response.get_data(as_text=True)
