from flask_template.models import events, groups, lessons, offers, threads, users


def test_every_page_loads_with_sample_data(app, client):
    result = app.test_cli_runner().invoke(args=["seed-db"])
    assert "Added sample data" in result.output

    client.post(
        "/auth/login", data={"email": "admin@obmeni.bg", "password": "Admin1234!"}
    )
    for rule in app.url_map.iter_rules():
        if "GET" in rule.methods and not rule.arguments and rule.endpoint != "static":
            response = client.get(rule.rule, follow_redirects=True)
            assert response.status_code < 400, rule.rule


def test_dynamic_pages_load_for_a_participant(app, client):
    app.test_cli_runner().invoke(args=["seed-db"])
    with app.app_context():
        maria = users.get_by_email("maria@obmeni.bg")["id"]
        offer_id = offers.list_for_user(maria)[0]["id"]
        lesson_id = lessons.for_user(maria)[0]["id"]
        event_id = events.latest(1)[0]["id"]
        group_id = groups.get_all()[0]["id"]
        thread_id = threads.for_user(maria)[0]["id"]

    client.post(
        "/auth/login", data={"email": "maria@obmeni.bg", "password": "Demo1234!"}
    )
    paths = [
        f"/offers/{offer_id}",
        f"/offers/{offer_id}/edit",
        f"/people/{maria}",
        f"/lessons/{lesson_id}",
        f"/events/{event_id}",
        f"/communities/{group_id}",
        f"/messages/{thread_id}",
    ]
    for path in paths:
        response = client.get(path, follow_redirects=True)
        assert response.status_code < 400, path
