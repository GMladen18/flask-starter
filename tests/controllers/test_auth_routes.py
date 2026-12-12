from flask_template.models import credits, users


def _register_data(**changes):
    data = {
        "first_name": "Мария",
        "last_name": "Иванова",
        "email": "maria@example.com",
        "password": "Test1234!",
        "password_again": "Test1234!",
        "birth_year": "1990",
        "terms": "on",
    }
    data.update(changes)
    return data


def test_register_creates_user_and_logs_in(app, client):
    response = client.post(
        "/auth/register", data=_register_data(), follow_redirects=True
    )
    assert response.status_code == 200
    assert "Добре дошъл" in response.get_data(as_text=True)
    with app.app_context():
        user = users.get_by_email("maria@example.com")
        assert user is not None
        assert user["is_minor"] == 0
        assert credits.balance(user["id"]) == 2


def test_register_rejects_mismatched_passwords(app, client):
    response = client.post(
        "/auth/register",
        data=_register_data(password_again="Different1!"),
        follow_redirects=True,
    )
    assert "двете пароли" in response.get_data(as_text=True).lower()
    with app.app_context():
        assert users.get_by_email("maria@example.com") is None


def test_minor_needs_guardian_consent(app, client):
    response = client.post(
        "/auth/register",
        data=_register_data(birth_year="2010"),
        follow_redirects=True,
    )
    assert "съгласие на родител" in response.get_data(as_text=True)
    with app.app_context():
        assert users.get_by_email("maria@example.com") is None


def test_login_and_logout(client, make_user, login):
    make_user("maria@example.com")
    response = login("maria@example.com")
    assert response.status_code == 302
    response = client.get("/profile", follow_redirects=True)
    assert response.status_code == 200
    response = client.post("/auth/logout", follow_redirects=True)
    assert response.status_code == 200
    assert "Излезе от профила" in response.get_data(as_text=True)


def test_wrong_password_is_rejected(client, make_user):
    make_user("maria@example.com")
    response = client.post(
        "/auth/login",
        data={"email": "maria@example.com", "password": "wrong"},
        follow_redirects=True,
    )
    assert "не са правилни" in response.get_data(as_text=True)


def test_csrf_is_required_when_enabled(app, client, make_user):
    make_user("maria@example.com")
    app.config["CSRF_ENABLED"] = True
    response = client.post(
        "/auth/login",
        data={"email": "maria@example.com", "password": "Test1234!"},
    )
    assert response.status_code == 400

    page = client.get("/auth/login").get_data(as_text=True)
    marker = 'name="_csrf" value="'
    token = page.split(marker, 1)[1].split('"', 1)[0]
    response = client.post(
        "/auth/login",
        data={
            "_csrf": token,
            "email": "maria@example.com",
            "password": "Test1234!",
        },
    )
    assert response.status_code == 302
