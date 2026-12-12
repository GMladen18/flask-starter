from flask_template.models import categories


def test_category_images_and_order(app):
    with app.app_context():
        first = categories.create(
            "Чужди езици",
            "chuzhdi-ezitsi",
            "🌍",
            "Езици",
            sort_order=1,
            image_url="img/categories/chuzhdi-ezitsi.jpg",
        )
        second = categories.create("Музика", "muzika", "🎵", "Музика", sort_order=2)
        rows = categories.get_all(active_only=True)
        assert [row["id"] for row in rows] == [first, second]
        assert rows[0]["image_url"].startswith("img/categories/")

        categories.update(
            first,
            "Чужди езици",
            "chuzhdi-ezitsi",
            "🌍",
            "Езици",
            1,
            True,
            "img/categories/new.jpg",
        )
        assert categories.get_by_id(first)["image_url"].endswith("new.jpg")


def test_delete_category_keeps_the_schema_safe(app):
    with app.app_context():
        category_id = categories.create("Тест", "test", "✦")
        categories.delete(category_id)
        assert categories.get_by_id(category_id) is None
