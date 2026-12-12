import os
import secrets

from flask import Flask

from . import labels
from .formatting import (
    asset_url,
    avatar_class,
    category_tone,
    credits_label,
    display_name,
    duration_label,
    format_date,
    format_date_long,
    format_date_weekday,
    format_datetime,
    format_time,
    initials,
    lessons_label,
    members_label,
    offers_label,
    places_label,
    requests_label,
    reviews_label,
    star_text,
)


def _secret_key(instance_path):
    """Use SECRET_KEY or keep a random local key in the instance folder."""
    configured = os.environ.get("SECRET_KEY")
    if configured:
        return configured
    key_path = os.path.join(instance_path, "secret_key")
    if os.path.isfile(key_path):
        with open(key_path, encoding="utf-8") as key_file:
            value = key_file.read().strip()
            if value:
                return value
    value = secrets.token_hex(32)
    with open(key_path, "w", encoding="utf-8") as key_file:
        key_file.write(value)
    return value


def create_app(test_config=None):
    """Create and configure the app (the application factory)."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=_secret_key(app.instance_path),
        DATABASE=os.path.join(app.instance_path, "flask_template.sqlite"),
        CSRF_ENABLED=True,
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "0") == "1",
        CITY="Добрич",
    )

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.from_mapping(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    from . import db

    db.init_app(app)

    from . import seed

    seed.init_app(app)

    from . import security

    security.init_app(app)

    from .controllers import register_controllers

    register_controllers(app)

    from .errors import register_error_handlers

    register_error_handlers(app)

    _add_template_helpers(app)
    return app


def _add_template_helpers(app):
    """Small display helpers available in every template."""
    app.add_template_filter(format_date, "date_bg")
    app.add_template_filter(format_date_long, "date_long")
    app.add_template_filter(format_date_weekday, "date_weekday")
    app.add_template_filter(format_time, "time_bg")
    app.add_template_filter(format_datetime, "datetime_bg")
    app.add_template_filter(duration_label, "duration")
    app.add_template_filter(initials, "initials")
    app.add_template_filter(display_name, "display_name")
    app.add_template_filter(avatar_class, "avatar_class")
    app.add_template_filter(star_text, "stars")
    app.add_template_filter(asset_url, "asset_url")
    app.add_template_filter(category_tone, "category_tone")
    app.add_template_filter(credits_label, "credits_label")
    app.add_template_filter(reviews_label, "reviews_label")
    app.add_template_filter(lessons_label, "lessons_label")
    app.add_template_filter(members_label, "members_label")
    app.add_template_filter(offers_label, "offers_label")
    app.add_template_filter(places_label, "places_label")
    app.add_template_filter(requests_label, "requests_label")

    app.jinja_env.globals.update(
        FORMATS=labels.FORMATS,
        LEVELS=labels.LEVELS,
        KINDS=labels.KINDS,
        AVAILABILITY_SLOTS=labels.AVAILABILITY_SLOTS,
        INITIATIVES=labels.INITIATIVES,
        OFFER_STATUSES=labels.OFFER_STATUSES,
        REQUEST_STATUSES=labels.REQUEST_STATUSES,
        LESSON_STATUSES=labels.LESSON_STATUSES,
        CREDIT_KINDS=labels.CREDIT_KINDS,
        VENUE_TYPES=labels.VENUE_TYPES,
        REQUEST_TYPES=labels.REQUEST_TYPES,
        INITIATIVE_REQUEST_STATUSES=labels.INITIATIVE_REQUEST_STATUSES,
        REPORT_STATUSES=labels.REPORT_STATUSES,
        REPORT_REASONS=labels.REPORT_REASONS,
        TEXT_SIZES=labels.TEXT_SIZES,
        PRESET_TOPICS=labels.PRESET_TOPICS,
        CITY="Добрич",
    )
