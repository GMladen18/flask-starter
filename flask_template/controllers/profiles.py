from datetime import date

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from ..models import (
    blocks,
    credits,
    groups,
    lesson_requests,
    lessons,
    messages,
    offers,
    reports,
    reviews,
    users,
)
from ..security import is_safe_url, login_required
from .common import (
    choice,
    ensure_profile_visible,
    http_url,
    integer,
    text,
)

bp = Blueprint("profiles", __name__)


def _profile_context(user_id, *, own=False):
    profile = users.get_by_id(user_id)
    if not profile:
        abort(404)
    if not own:
        ensure_profile_visible(profile)
    show_details = bool(
        own or profile["profile_public"] or (g.user and g.user["is_admin"])
    )
    return {
        "profile": profile,
        "profile_offers": offers.list_for_user(user_id, include_removed=False),
        "profile_reviews": reviews.for_user(user_id, limit=12),
        "profile_groups": groups.for_user(user_id),
        "show_details": show_details,
        "is_own": own,
        "is_blocked": bool(g.user and blocks.is_blocked(g.user["id"], user_id)),
        "can_message": bool(g.user and messages.can_send(g.user["id"], user_id)),
        "rating": reviews.summary(user_id),
    }


@bp.route("/profile")
@login_required
def me():
    """The signed-in person's own dashboard."""
    context = _profile_context(g.user["id"], own=True)
    context.update(
        {
            "upcoming_lessons": lessons.upcoming(g.user["id"], limit=6),
            "pending_requests": lesson_requests.pending_for_teacher(g.user["id"]),
            "sent_requests": lesson_requests.list_for_user(g.user["id"]),
            "my_groups": groups.for_user(g.user["id"]),
            "balance": credits.balance(g.user["id"]),
            "credit_totals": credits.totals(g.user["id"]),
            "blocked_people": blocks.list_blocked(g.user["id"]),
        }
    )
    return render_template("profiles/me.html", **context)


@bp.route("/people/<int:user_id>")
def detail(user_id):
    """A public profile."""
    context = _profile_context(user_id, own=bool(g.user and g.user["id"] == user_id))
    return render_template("profiles/detail.html", **context)


@bp.route("/profile/edit", methods=("GET", "POST"))
@login_required
def edit():
    """Edit the public part of a profile."""
    if request.method == "POST":
        first_name = text(request.form, "first_name", 60)
        last_name = text(request.form, "last_name", 60)
        bio = text(request.form, "bio", 1500)
        interests = text(request.form, "interests", 500)
        preferred_format = choice(
            request.form, "preferred_format", ("online", "in_person", "both"), "both"
        )
        availability = text(request.form, "availability", 300)
        availability_slot = choice(
            request.form,
            "availability_slot",
            ("weekdays", "weekends", "evenings", "flexible"),
            "flexible",
        )
        avatar_url = http_url(request.form.get("avatar_url"))
        birth_year = (
            integer(request.form, "birth_year", 0, 1900, date.today().year) or None
        )
        if g.user["is_minor"]:
            still_minor = bool(birth_year and date.today().year - birth_year - 1 < 18)
            if not still_minor:
                flash(
                    "За промяна на възрастта на непълнолетен профил "
                    "се свържи с администратор.",
                    "error",
                )
                birth_year = g.user["birth_year"]

        errors = []
        if len(first_name) < 2 or len(last_name) < 2:
            errors.append("Напиши име и фамилия.")
        if len(bio) > 1500:
            errors.append("Представянето е твърде дълго.")
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "profiles/edit.html", profile=g.user, form=request.form
            )

        users.update_profile(
            g.user["id"],
            first_name=first_name,
            last_name=last_name,
            avatar_url=avatar_url,
            bio=bio,
            interests=interests,
            preferred_format=preferred_format,
            availability=availability,
            availability_slot=availability_slot,
            birth_year=birth_year,
        )
        flash("Профилът е обновен.", "success")
        return redirect(url_for("profiles.me"))

    return render_template("profiles/edit.html", profile=g.user, form={})


@bp.route("/settings", methods=("GET", "POST"))
@login_required
def settings():
    """Privacy, accessibility and account settings."""
    if request.method == "POST":
        users.update_settings(
            g.user["id"],
            profile_public=bool(request.form.get("profile_public")),
            show_availability=bool(request.form.get("show_availability")),
            allow_messages=bool(request.form.get("allow_messages")),
            simple_mode=bool(request.form.get("simple_mode")),
            text_size=choice(
                request.form, "text_size", ("normal", "large", "xlarge"), "normal"
            ),
        )
        session.pop("simple_mode", None)
        session.pop("text_size", None)
        flash("Настройките са запазени.", "success")
        return redirect(url_for("profiles.settings"))

    return render_template(
        "profiles/settings.html",
        blocked_people=blocks.list_blocked(g.user["id"]),
    )


@bp.route("/settings/password", methods=("POST",))
@login_required
def change_password():
    """Change the password after checking the old one."""
    current = request.form.get("current_password", "")
    new = request.form.get("new_password", "")
    again = request.form.get("new_password_again", "")
    if not check_password_hash(g.user["password_hash"], current):
        flash("Текущата парола не е правилна.", "error")
    elif len(new) < 8:
        flash("Новата парола трябва да е поне 8 знака.", "error")
    elif new != again:
        flash("Двете нови пароли не съвпадат.", "error")
    else:
        users.update_password(g.user["id"], generate_password_hash(new))
        flash("Паролата е сменена.", "success")
    return redirect(url_for("profiles.settings"))


@bp.route("/settings/delete", methods=("POST",))
@login_required
def delete_account():
    """Delete the profile and all personal data."""
    password = request.form.get("password", "")
    if not check_password_hash(g.user["password_hash"], password):
        flash("Паролата не е правилна. Профилът не е изтрит.", "error")
        return redirect(url_for("profiles.settings"))
    users.delete(g.user["id"])
    session.clear()
    flash("Профилът и личните ти данни са изтрити.", "success")
    return redirect(url_for("main.home"))


@bp.route("/people/<int:user_id>/block", methods=("POST",))
@login_required
def block(user_id):
    """Block another person."""
    if user_id == g.user["id"]:
        abort(400)
    users_target = users.get_by_id(user_id)
    if not users_target:
        abort(404)
    blocks.block(g.user["id"], user_id)
    flash("Този участник е блокиран. Няма да виждате обявите си взаимно.", "success")
    return redirect(url_for("profiles.settings"))


@bp.route("/people/<int:user_id>/unblock", methods=("POST",))
@login_required
def unblock(user_id):
    """Remove a block."""
    blocks.unblock(g.user["id"], user_id)
    flash("Блокирането е премахнато.", "success")
    next_url = request.form.get("next", "")
    if is_safe_url(next_url):
        return redirect(next_url)
    return redirect(url_for("profiles.settings"))


@bp.route("/people/<int:user_id>/report", methods=("POST",))
@login_required
def report(user_id):
    """Report a person for the administrators to review."""
    target = users.get_by_id(user_id)
    if not target:
        abort(404)
    reason = choice(
        request.form,
        "reason",
        ("spam", "harassment", "fraud", "privacy", "safety", "other"),
        "",
    )
    if not reason:
        flash("Избери причина за доклада.", "error")
        return redirect(url_for("profiles.detail", user_id=user_id))
    if user_id == g.user["id"]:
        abort(400)
    reports.create(
        g.user["id"],
        reason,
        text(request.form, "details", 1000),
        reported_user_id=user_id,
    )
    flash("Докладът е изпратен. Администратор ще го прегледа.", "success")
    return redirect(url_for("profiles.detail", user_id=user_id))
