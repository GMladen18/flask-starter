from datetime import date

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from ..models import credits, users
from ..security import is_safe_url
from .common import integer, text, valid_email

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.route("/register", methods=("GET", "POST"))
def register():
    """Create a new account."""
    if request.method == "POST":
        first_name = text(request.form, "first_name", 60)
        last_name = text(request.form, "last_name", 60)
        email = valid_email(request.form.get("email"))
        password = request.form.get("password", "")
        password_again = request.form.get("password_again", "")
        birth_year = integer(request.form, "birth_year", 0, 1900, date.today().year)
        guardian_consent = bool(request.form.get("guardian_consent"))
        terms = bool(request.form.get("terms"))

        errors = []
        if len(first_name) < 2 or len(last_name) < 2:
            errors.append("Напиши име и фамилия.")
        if not email:
            errors.append("Напиши валиден имейл.")
        if len(password) < 8:
            errors.append("Паролата трябва да е поне 8 знака.")
        if password != password_again:
            errors.append("Двете пароли не съвпадат.")
        if not terms:
            errors.append("Трябва да приемеш условията за ползване.")
        is_minor = bool(birth_year and date.today().year - birth_year - 1 < 18)
        if is_minor and not guardian_consent:
            errors.append("За участници под 18 години е нужно съгласие на родител.")

        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "auth/register.html",
                form=request.form,
            )

        user_id = users.create(
            first_name,
            last_name,
            email,
            generate_password_hash(password),
            birth_year=birth_year or None,
            guardian_consent=guardian_consent,
        )
        if not user_id:
            flash("Вече има профил с този имейл.", "error")
            return render_template("auth/register.html", form=request.form)

        credits.grant_welcome(user_id)
        session.clear()
        session["user_id"] = user_id
        flash("Добре дошъл в „Обмени умение“!", "success")
        return redirect(url_for("main.home"))

    return render_template("auth/register.html", form={})


@bp.route("/login", methods=("GET", "POST"))
def login():
    """Sign in with email and password."""
    next_url = request.args.get("next", "")
    if request.method == "POST":
        email = valid_email(request.form.get("email"))
        password = request.form.get("password", "")
        next_url = request.form.get("next", "")
        user = users.get_by_email(email) if email else None
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Имейлът или паролата не са правилни.", "error")
            return render_template("auth/login.html", next_url=next_url)
        if user["is_blocked"]:
            flash("Този профил е блокиран.", "error")
            return render_template("auth/login.html", next_url=next_url)

        session.clear()
        session["user_id"] = user["id"]
        flash("Влезе успешно.", "success")
        if is_safe_url(next_url):
            return redirect(next_url)
        return redirect(url_for("main.home"))

    return render_template("auth/login.html", next_url=next_url)


@bp.route("/logout", methods=("POST",))
def logout():
    """Sign out and return to the home page."""
    session.clear()
    flash("Излезе от профила си.", "info")
    return redirect(url_for("main.home"))
