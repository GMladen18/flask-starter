from flask_template.models import categories, events, lessons, messages, offers, users


def test_seed_db_adds_sample_data(app):
    result = app.test_cli_runner().invoke(args=["seed-db"])
    assert "Added sample data" in result.output
    with app.app_context():
        assert users.count() >= 8
        assert categories.count() >= 10
        assert all(row["image_url"] for row in categories.get_all())
        assert offers.count_active() >= 10
        assert lessons.count_completed() >= 3
        assert events.count_upcoming() >= 4
        assert messages.count() >= 1
