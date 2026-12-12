from flask_template.models import blocks


def test_block_and_unblock(app, make_user):
    first = make_user("one@example.com")
    second = make_user("two@example.com")
    with app.app_context():
        blocks.block(first, second)
        assert blocks.is_blocked(first, second) is True
        assert second in blocks.blocked_ids(first)
        blocks.unblock(first, second)
        assert blocks.is_blocked(first, second) is False


def test_cannot_block_yourself(app, make_user):
    user_id = make_user()
    with app.app_context():
        blocks.block(user_id, user_id)
        assert blocks.is_blocked(user_id, user_id) is False
