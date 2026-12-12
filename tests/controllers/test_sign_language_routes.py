def test_course_overview_loads(client):
    response = client.get("/sign-language/")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Жестов език" in page
    assert "Първи контакт" in page
    assert "Четири кратки урока" in page


def test_lesson_has_video_captions_transcript_and_quiz(client):
    response = client.get("/sign-language/greetings")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "<video" in page
    assert 'kind="captions"' in page
    assert "Транскрипция" in page
    assert "data-quiz" in page
    assert "Провери" in page


def test_unknown_lesson_returns_404(client):
    assert client.get("/sign-language/unknown").status_code == 404


def test_complete_lesson_is_remembered(client):
    response = client.post(
        "/sign-language/greetings/complete", data={}, follow_redirects=True
    )
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Урокът е отбелязан като завършен" in page
    overview = client.get("/sign-language/").get_data(as_text=True)
    assert "Завършен" in overview


def test_captions_and_video_files_are_served(client):
    video = client.get("/static/videos/sign-greetings.mp4")
    captions = client.get("/static/videos/sign-greetings.vtt")
    assert video.status_code == 200
    assert captions.status_code == 200
    assert captions.data.startswith(b"WEBVTT")
