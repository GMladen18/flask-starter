from . import (
    admin,
    auth,
    credits,
    design_lab,
    events,
    groups,
    initiatives,
    lessons,
    main,
    matches,
    messages,
    offers,
    profiles,
    sign_language,
)


def register_controllers(app):
    """Register every controller (blueprint) here. One line per controller."""
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(profiles.bp)
    app.register_blueprint(offers.bp)
    app.register_blueprint(matches.bp)
    app.register_blueprint(messages.bp)
    app.register_blueprint(lessons.bp)
    app.register_blueprint(credits.bp)
    app.register_blueprint(groups.bp)
    app.register_blueprint(events.bp)
    app.register_blueprint(initiatives.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(sign_language.bp)
    app.register_blueprint(design_lab.bp)
