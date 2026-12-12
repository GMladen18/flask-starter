def test_robots_txt(client):
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert b"Sitemap:" in response.data


def test_sitemap_contains_public_pages(client):
    response = client.get("/sitemap.xml")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "<loc>" in page
    assert "/skills" in page
    assert "/sign-language/" in page


def test_home_has_seo_and_hero_image(client):
    page = client.get("/").get_data(as_text=True)
    assert 'property="og:title"' in page
    assert "img/hero/learning.jpg" in page
    assert 'rel="canonical"' in page


def test_manifest_and_icons_are_served(client):
    manifest = client.get("/static/manifest.webmanifest")
    icon = client.get("/static/img/icon-192.png")
    assert manifest.status_code == 200
    assert "Обмени" in manifest.get_data(as_text=True)
    assert icon.status_code == 200


def test_service_worker_is_served_from_root(client):
    response = client.get("/sw.js")
    assert response.status_code == 200
    assert "javascript" in response.headers["Content-Type"]
    assert response.headers["Service-Worker-Allowed"] == "/"


def test_offline_and_install_pages(client):
    assert client.get("/offline").status_code == 200
    assert client.get("/install").status_code == 200


def test_home_links_to_manifest(client):
    page = client.get("/").get_data(as_text=True)
    assert 'rel="manifest"' in page
    assert "apple-touch-icon" in page
