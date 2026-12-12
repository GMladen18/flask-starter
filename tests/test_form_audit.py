import re


def _concrete_path(rule):
    """Replace URL parameters with safe demo ids."""
    path = rule
    path = path.replace("<initiative>", "connected")
    path = re.sub(r"<[^>]+>", "1", path)
    return path


def test_empty_post_forms_never_crash(app, client):
    app.test_cli_runner().invoke(args=["seed-db"])
    client.post(
        "/auth/login",
        data={"email": "admin@obmeni.bg", "password": "Admin1234!"},
    )
    skipped = {"auth.login", "auth.register", "auth.logout"}
    for rule in app.url_map.iter_rules():
        if "POST" not in rule.methods or rule.endpoint in skipped:
            continue
        path = _concrete_path(rule.rule)
        response = client.post(path, data={}, follow_redirects=True)
        assert response.status_code < 500, (rule.endpoint, path, response.status_code)
