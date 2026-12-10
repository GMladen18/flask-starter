import pytest


@pytest.fixture
def lab(app, tmp_path, monkeypatch):
    """A fake design lab folder with one topic that has designs A and B."""
    topic = tmp_path / "templates" / "design_lab" / "home-hero"
    topic.mkdir(parents=True)
    for variant in ("a", "b"):
        (topic / f"{variant}.html").write_text(f"Design {variant} here")
    loader = app.jinja_loader  # find the real templates before moving root_path
    loader.searchpath.insert(0, str(tmp_path / "templates"))
    monkeypatch.setattr(app, "root_path", str(tmp_path))
    return app


@pytest.fixture
def empty_lab(app, tmp_path, monkeypatch):
    """An empty design lab folder, whatever designs the real project holds right now."""
    app.jinja_loader  # noqa: B018 (find the real templates before moving root_path)
    monkeypatch.setattr(app, "root_path", str(tmp_path))
    return app


def test_index_without_designs(empty_lab, client):
    response = client.get("/design-lab/")
    assert b"No design options yet" in response.data


def test_index_lists_topics(lab, client):
    assert b"home-hero" in client.get("/design-lab/").data


def test_compare_shows_each_variant(lab, client):
    response = client.get("/design-lab/home-hero/")
    assert b"Design A" in response.data
    assert b"Design B" in response.data
    assert b"Design C" not in response.data


def test_show_one_variant(lab, client):
    assert client.get("/design-lab/home-hero/b").data == b"Design b here"


def test_unknown_topic_or_variant_is_404(lab, client):
    assert client.get("/design-lab/nope/").status_code == 404
    assert client.get("/design-lab/home-hero/c").status_code == 404
    assert client.get("/design-lab/home-hero/..").status_code == 404


def test_hidden_outside_development(app, client):
    app.testing = False
    assert client.get("/design-lab/").status_code == 404
