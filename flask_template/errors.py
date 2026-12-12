"""Friendly error pages instead of raw Flask errors."""

from flask import render_template


def register_error_handlers(app):
    """Attach the 400, 403, 404 and 500 pages to the app."""

    @app.errorhandler(400)
    def bad_request(error):
        return render_template(
            "errors/error.html",
            code=400,
            title="Нещо в заявката е неправилно",
            message=(
                "Опитай отново. Ако проблемът остане, върни се на началната страница."
            ),
        ), 400

    @app.errorhandler(403)
    def forbidden(error):
        return render_template(
            "errors/error.html",
            code=403,
            title="Нямаш достъп до тази страница",
            message="Тази част е само за администратори или за собственика на профила.",
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "errors/error.html",
            code=404,
            title="Страницата не е намерена",
            message="Възможно е връзката да е стара или страницата да е преместена.",
        ), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template(
            "errors/error.html",
            code=500,
            title="Нещо се обърка",
            message="Опитай отново след малко. Данните ти не са загубени.",
        ), 500
