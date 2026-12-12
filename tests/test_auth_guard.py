PROTECTED_PAGES = (
    "/profile",
    "/profile/edit",
    "/settings",
    "/matches",
    "/messages/",
    "/requests",
    "/calendar",
    "/credits",
    "/offers/new",
    "/communities/new",
    "/events/new",
    "/mentor",
    "/admin/",
    "/admin/users",
)


def test_guest_is_redirected_to_login(client):
    for path in PROTECTED_PAGES:
        response = client.get(path)
        assert response.status_code == 302, path
        assert "/auth/login" in response.headers["Location"], path
