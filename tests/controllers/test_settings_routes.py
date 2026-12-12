from flask_template.models import users


def test_change_password_requires_current_password(app, client, make_user, login):
    make_user("maria@example.com")
    login("maria@example.com")
    response = client.post(
        "/settings/password",
        data={
            "current_password": "wrong",
            "new_password": "NewPass123!",
            "new_password_again": "NewPass123!",
        },
        follow_redirects=True,
    )
    assert "не е правилна" in response.get_data(as_text=True)
    with app.app_context():
        assert users.get_by_email("maria@example.com")


def test_change_password_then_login_with_new_password(app, client, make_user, login):
    make_user("maria@example.com")
    login("maria@example.com")
    client.post(
        "/settings/password",
        data={
            "current_password": "Test1234!",
            "new_password": "NewPass123!",
            "new_password_again": "NewPass123!",
        },
    )
    client.post("/auth/logout")
    response = client.post(
        "/auth/login",
        data={"email": "maria@example.com", "password": "NewPass123!"},
    )
    assert response.status_code == 302


def test_privacy_settings_are_saved(app, client, make_user, login):
    user_id = make_user("maria@example.com")
    login("maria@example.com")
    client.post(
        "/settings",
        data={
            "profile_public": "on",
            "allow_messages": "on",
            "text_size": "large",
        },
    )
    with app.app_context():
        row = users.get_by_id(user_id)
        assert row["show_availability"] == 0
        assert row["simple_mode"] == 0
        assert row["text_size"] == "large"


def test_delete_account_needs_the_right_password(app, client, make_user, login):
    make_user("maria@example.com")
    login("maria@example.com")
    response = client.post(
        "/settings/delete",
        data={"password": "wrong"},
        follow_redirects=True,
    )
    assert "Профилът не е изтрит" in response.get_data(as_text=True)
    with app.app_context():
        assert users.get_by_email("maria@example.com") is not None

    response = client.post(
        "/settings/delete",
        data={"password": "Test1234!"},
        follow_redirects=True,
    )
    assert "личните ти данни са изтрити" in response.get_data(as_text=True)
    with app.app_context():
        assert users.get_by_email("maria@example.com") is None
