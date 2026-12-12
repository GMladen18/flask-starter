import sqlite3

import pytest

from flask_template.models import groups


def test_create_join_and_leave_group(app, make_user):
    owner = make_user("owner@example.com", first_name="Мария")
    member = make_user("member@example.com", first_name="Георги")
    with app.app_context():
        group_id = groups.create(
            owner,
            "Немски за начинаещи",
            "Група за начинаещи, които искат да учат немски заедно.",
        )
        group = groups.get_by_id(group_id)
        assert group["member_count"] == 1
        assert groups.is_member(group_id, owner) is True
        groups.join(group_id, member)
        assert groups.get_by_id(group_id)["member_count"] == 2
        assert groups.is_member(group_id, member) is True
        groups.leave(group_id, member)
        assert groups.is_member(group_id, member) is False


def test_duplicate_group_name_is_rejected(app, make_user):
    owner = make_user()
    with app.app_context():
        groups.create(owner, "Творческа работилница", "Първа група.")
        with pytest.raises(sqlite3.IntegrityError):
            groups.create(owner, "Творческа работилница", "Втора група.")
