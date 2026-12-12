from flask_template.models import initiative_requests, mentors


def test_connected_page_loads(client):
    response = client.get("/connected-generations")
    assert response.status_code == 200
    assert "Свързани поколения" in response.get_data(as_text=True)


def test_request_on_behalf_needs_consent(app, client, make_user, login):
    make_user("maria@example.com")
    login("maria@example.com")
    response = client.post(
        "/initiatives/connected/request",
        data={
            "request_type": "need_help",
            "topic": "Viber",
            "on_behalf_name": "Стефка",
        },
        follow_redirects=True,
    )
    assert "нужно неговото съгласие" in response.get_data(as_text=True)
    with app.app_context():
        assert initiative_requests.count_open() == 0


def test_volunteer_request_is_saved(app, client, make_user, login):
    make_user("maria@example.com")
    login("maria@example.com")
    response = client.post(
        "/initiatives/connected/request",
        data={
            "request_type": "volunteer",
            "topic": "Смартфон и Viber",
            "details": "Мога да помагам в библиотеката.",
            "preferred_format": "in_person",
            "availability": "Събота",
        },
        follow_redirects=True,
    )
    assert "Заявката е изпратена" in response.get_data(as_text=True)
    with app.app_context():
        assert initiative_requests.count_open() == 1


def test_minor_cannot_create_a_mentor_profile(app, client, make_user, login):
    make_user("nina@example.com", birth_year=2010)
    login("nina@example.com")
    response = client.get("/mentor", follow_redirects=True)
    assert "само за пълнолетни" in response.get_data(as_text=True)
    with app.app_context():
        assert mentors.count(verified_only=False) == 0


def test_adult_can_create_a_mentor_profile(app, client, make_user, login):
    user_id = make_user("mentor@example.com", birth_year=1985)
    login("mentor@example.com")
    response = client.post(
        "/mentor",
        data={
            "headline": "HR специалист с опит",
            "experience": "Осем години опит в подбор на хора и интервюта.",
            "specialization": "CV и интервю",
            "qualifications": "Бакалавър по HR",
            "availability": "Събота",
        },
        follow_redirects=True,
    )
    assert "Менторският профил е запазен" in response.get_data(as_text=True)
    with app.app_context():
        assert mentors.get_by_user(user_id)["headline"] == "HR специалист с опит"
