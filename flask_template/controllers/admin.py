from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

from ..models import (
    categories,
    credits,
    events,
    initiative_requests,
    mentors,
    offers,
    reports,
    stats,
    users,
)
from ..security import admin_required
from ..slugs import unique_slug
from .common import choice, integer, text

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@admin_required
def dashboard():
    """The administrator's overview."""
    return render_template(
        "admin/dashboard.html",
        stats=stats.admin_dashboard(),
        latest_reports=reports.list_all()[:5],
    )


@bp.route("/users")
@admin_required
def user_list():
    """Every registered person."""
    return render_template("admin/users.html", users=users.list_all())


@bp.route("/users/<int:user_id>/block", methods=("POST",))
@admin_required
def block_user(user_id):
    """Block or unblock an account."""
    if user_id == g.user["id"]:
        abort(400)
    target = users.get_by_id(user_id)
    if not target:
        abort(404)
    requested = request.form.get("value", "")
    if requested == "block":
        blocked = True
    elif requested == "unblock":
        blocked = False
    else:
        blocked = not target["is_blocked"]
    users.set_blocked(user_id, blocked)
    flash(
        "Профилът е блокиран." if blocked else "Блокирането е премахнато.",
        "success",
    )
    return redirect(url_for("admin.user_list"))


@bp.route("/users/<int:user_id>/admin", methods=("POST",))
@admin_required
def make_admin(user_id):
    """Give or remove administrator rights."""
    if user_id == g.user["id"]:
        abort(400)
    target = users.get_by_id(user_id)
    if not target:
        abort(404)
    if target["is_minor"]:
        flash(
            "Непълнолетен профил не може да получава администраторски права.", "error"
        )
        return redirect(url_for("admin.user_list"))
    users.set_admin(user_id, not target["is_admin"])
    flash("Правата са обновени.", "success")
    return redirect(url_for("admin.user_list"))


@bp.route("/users/<int:user_id>/verify", methods=("POST",))
@admin_required
def verify_adult(user_id):
    """Mark a volunteer as checked for in-person work with minors."""
    target = users.get_by_id(user_id)
    if not target:
        abort(404)
    if target["is_minor"]:
        flash("Непълнолетен профил не може да бъде проверен доброволец.", "error")
        return redirect(url_for("admin.user_list"))
    users.set_verified_adult(user_id, not target["verified_adult"])
    flash("Проверката за доброволец е обновена.", "success")
    return redirect(url_for("admin.user_list"))


@bp.route("/users/<int:user_id>/credits", methods=("POST",))
@admin_required
def adjust_credits(user_id):
    """Correct a balance with a recorded transaction."""
    target = users.get_by_id(user_id)
    if not target:
        abort(404)
    amount = integer(request.form, "amount", 0, -10, 10)
    description = text(request.form, "description", 200)
    if amount == 0 or not description:
        flash("Напиши сума и причина за корекцията.", "error")
    elif credits.grant_adjustment(user_id, amount, description):
        flash("Корекцията е записана.", "success")
    else:
        flash("Корекцията би направила баланса отрицателен.", "error")
    return redirect(url_for("admin.user_list"))


@bp.route("/offers")
@admin_required
def offer_list():
    """Every offer, including removed ones."""
    return render_template("admin/offers.html", offers=offers.admin_list())


@bp.route("/offers/<int:offer_id>/status", methods=("POST",))
@admin_required
def offer_status(offer_id):
    """Hide or restore an offer."""
    offer = offers.get_raw(offer_id)
    if not offer:
        abort(404)
    status = choice(request.form, "status", ("active", "removed"), "removed")
    offers.set_status(offer_id, status)
    flash(
        "Обявата е скрита." if status == "removed" else "Обявата е възстановена.",
        "success",
    )
    return redirect(url_for("admin.offer_list"))


@bp.route("/reports")
@admin_required
def report_list():
    """Reports sent by participants."""
    status = choice(
        request.form or request.args, "status", ("open", "resolved", "dismissed"), ""
    )
    return render_template(
        "admin/reports.html",
        reports=reports.list_all(status),
        status=status,
    )


@bp.route("/reports/<int:report_id>/status", methods=("POST",))
@admin_required
def report_status(report_id):
    """Resolve or dismiss a report."""
    report = reports.get_by_id(report_id)
    if not report:
        abort(404)
    status = choice(request.form, "status", ("resolved", "dismissed"), "resolved")
    reports.set_status(report_id, status)
    flash("Докладът е обработен.", "success")
    return redirect(url_for("admin.report_list"))


@bp.route("/categories", methods=("GET", "POST"))
@admin_required
def category_list():
    """See and create categories."""
    if request.method == "POST":
        name = text(request.form, "name", 80)
        description = text(request.form, "description", 300)
        icon = text(request.form, "icon", 8) or "✦"
        image_url = text(request.form, "image_url", 500)
        if len(name) < 2:
            flash("Напиши име на категорията.", "error")
        else:
            existing = {row["slug"] for row in categories.get_all()}
            slug = unique_slug(name, lambda value: value in existing)
            try:
                categories.create(
                    name,
                    slug,
                    icon,
                    description,
                    integer(request.form, "sort_order", 0, 0, 999),
                    image_url,
                )
                flash("Категорията е добавена.", "success")
            except Exception:
                flash("Категория с това име вече съществува.", "error")
        return redirect(url_for("admin.category_list"))
    return render_template("admin/categories.html", categories=categories.get_all())


@bp.route("/categories/<int:category_id>/edit", methods=("GET", "POST"))
@admin_required
def category_edit(category_id):
    """Edit one category."""
    category = categories.get_by_id(category_id)
    if not category:
        abort(404)
    if request.method == "POST":
        name = text(request.form, "name", 80)
        description = text(request.form, "description", 300)
        icon = text(request.form, "icon", 8) or "✦"
        image_url = text(request.form, "image_url", 500)
        if len(name) < 2:
            flash("Напиши име на категорията.", "error")
        else:
            existing = {
                row["slug"] for row in categories.get_all() if row["id"] != category_id
            }
            slug = unique_slug(name, lambda value: value in existing)
            try:
                categories.update(
                    category_id,
                    name,
                    slug,
                    icon,
                    description,
                    integer(request.form, "sort_order", 0, 0, 999),
                    bool(request.form.get("is_active")),
                    image_url,
                )
                flash("Категорията е обновена.", "success")
                return redirect(url_for("admin.category_list"))
            except Exception:
                flash("Категория с това име вече съществува.", "error")
    return render_template("admin/category_form.html", category=category)


@bp.route("/categories/<int:category_id>/delete", methods=("POST",))
@admin_required
def category_delete(category_id):
    """Delete a category without touching the offers."""
    if not categories.get_by_id(category_id):
        abort(404)
    categories.delete(category_id)
    flash("Категорията е изтрита. Обявите остават без категория.", "success")
    return redirect(url_for("admin.category_list"))


@bp.route("/initiatives")
@admin_required
def initiative_list():
    """All requests from the three public initiatives."""
    return render_template(
        "admin/initiatives.html",
        requests=initiative_requests.list_all(),
    )


@bp.route("/initiatives/<int:request_id>/status", methods=("POST",))
@admin_required
def initiative_status(request_id):
    """Move an initiative request to open, matched or closed."""
    row = initiative_requests.get_by_id(request_id)
    if not row:
        abort(404)
    status = choice(request.form, "status", ("open", "matched", "closed"), "open")
    initiative_requests.set_status(request_id, status)
    flash("Статусът е обновен.", "success")
    return redirect(url_for("admin.initiative_list"))


@bp.route("/events")
@admin_required
def event_list():
    """Every event for moderation."""
    return render_template("admin/events.html", events=events.admin_list())


@bp.route("/events/<int:event_id>/cancel", methods=("POST",))
@admin_required
def event_cancel(event_id):
    """Cancel an event from the admin panel."""
    if not events.get_by_id(event_id):
        abort(404)
    events.cancel(event_id)
    flash("Събитието е отменено.", "success")
    return redirect(url_for("admin.event_list"))


@bp.route("/events/<int:event_id>/delete", methods=("POST",))
@admin_required
def event_delete(event_id):
    """Delete an event from the admin panel."""
    if not events.get_by_id(event_id):
        abort(404)
    events.delete(event_id)
    flash("Събитието е изтрито.", "success")
    return redirect(url_for("admin.event_list"))


@bp.route("/mentors")
@admin_required
def mentor_list():
    """Review volunteer mentor profiles."""
    return render_template(
        "admin/mentors.html",
        mentors=mentors.list_mentors(verified_only=False),
    )


@bp.route("/mentors/<int:user_id>/verify", methods=("POST",))
@admin_required
def mentor_verify(user_id):
    """Mark a mentor's experience as checked."""
    mentor = mentors.get_by_user(user_id)
    if not mentor:
        abort(404)
    mentors.set_verified(user_id, not mentor["is_verified"])
    flash("Менторският профил е обновен.", "success")
    return redirect(url_for("admin.mentor_list"))
