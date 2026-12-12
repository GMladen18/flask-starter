from flask_template.models import groups


def _group_data(**changes):
    data = {
        "name": "Немски за начинаещи",
        "description": "Група за начинаещи, които искат да учат немски заедно.",
        "meeting_info": "Сряда 18:00, библиотека",
        "category_id": "",
    }
    data.update(changes)
    return data


def test_user_can_create_and_join_a_group(app, client, make_user, login):
    owner = make_user("owner@example.com")
    member = make_user("member@example.com")
    login("owner@example.com")
    response = client.post(
        "/communities/new", data=_group_data(), follow_redirects=True
    )
    assert "Общността е създадена" in response.get_data(as_text=True)
    with app.app_context():
        group_id = groups.for_user(owner)[0]["id"]

    client.post("/auth/logout")
    login("member@example.com")
    response = client.post(
        f"/communities/{group_id}/join", data={}, follow_redirects=True
    )
    assert "Присъедини се" in response.get_data(as_text=True)
    with app.app_context():
        assert groups.is_member(group_id, member) is True


def test_invalid_group_is_rejected(app, client, make_user, login):
    make_user("owner@example.com")
    login("owner@example.com")
    response = client.post(
        "/communities/new",
        data=_group_data(name="а", description="кратко"),
        follow_redirects=True,
    )
    assert "Напиши име и описание" in response.get_data(as_text=True)
    with app.app_context():
        assert groups.count() == 0


def test_only_owner_can_edit_group(app, client, make_user, login):
    owner = make_user("owner@example.com")
    make_user("other@example.com")
    with app.app_context():
        group_id = groups.create(owner, "Тестова група", "Описание на тестовата група.")
    login("other@example.com")
    assert client.get(f"/communities/{group_id}/edit").status_code == 403
