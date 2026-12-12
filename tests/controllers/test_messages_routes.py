from flask_template.models import messages, threads


def test_participant_can_open_and_send_in_thread(app, client, make_user, login):
    first = make_user("one@example.com", first_name="Мария")
    second = make_user("two@example.com", first_name="Георги")
    with app.app_context():
        thread_id = threads.get_or_create(first, second)
        messages.create(thread_id, second, "Здравей!")
    login("one@example.com")
    response = client.get(f"/messages/{thread_id}")
    assert response.status_code == 200
    assert "Здравей!" in response.get_data(as_text=True)
    response = client.post(
        f"/messages/{thread_id}/send",
        data={"body": "Здравей и от мен!"},
        follow_redirects=True,
    )
    assert "Здравей и от мен!" in response.get_data(as_text=True)


def test_outsider_cannot_open_a_thread(app, client, make_user, login):
    first = make_user("one@example.com")
    second = make_user("two@example.com")
    make_user("three@example.com")
    with app.app_context():
        thread_id = threads.get_or_create(first, second)
    login("three@example.com")
    assert client.get(f"/messages/{thread_id}").status_code == 404


def test_start_conversation_creates_thread(app, client, make_user, login):
    first = make_user("one@example.com")
    second = make_user("two@example.com")
    login("one@example.com")
    response = client.post(
        "/messages/start",
        data={"user_id": str(second), "body": "Здравей!"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        conversations = threads.for_user(first)
        assert len(conversations) == 1
        assert conversations[0]["other_id"] == second


def test_blocked_user_cannot_start_conversation(app, client, make_user, login):
    first = make_user("one@example.com")
    second = make_user("two@example.com")
    from flask_template.models import blocks

    with app.app_context():
        blocks.block(second, first)
    login("one@example.com")
    response = client.post(
        "/messages/start",
        data={"user_id": str(second), "body": "Здравей!"},
        follow_redirects=True,
    )
    assert "Не можеш да започнеш разговор" in response.get_data(as_text=True)
