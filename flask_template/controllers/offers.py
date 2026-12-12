from datetime import date, timedelta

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
    lesson_requests,
    messages,
    offers,
    reports,
    reviews,
    threads,
    users,
)
from ..security import login_required
from .common import (
    choice,
    ensure_profile_visible,
    integer,
    text,
    validate_lesson_request,
    validate_offer,
)

bp = Blueprint("offers", __name__)


def _search_filters():
    return {
        "query": text(request.args, "q", 100),
        "kind": choice(request.args, "kind", ("teach", "learn"), ""),
        "category_id": integer(request.args, "category", 0) or None,
        "format": choice(request.args, "format", ("online", "in_person"), ""),
        "level": choice(
            request.args, "level", ("beginner", "intermediate", "advanced"), ""
        ),
        "availability_slot": choice(
            request.args,
            "availability",
            ("weekdays", "weekends", "evenings", "flexible"),
            "",
        ),
        "initiative": choice(
            request.args, "initiative", ("connected", "first", "local"), ""
        ),
        "sort": choice(
            request.args, "sort", ("newest", "oldest", "popular", "rating"), "newest"
        ),
    }


def _render_list(page_title, heading, kind=""):
    filters = _search_filters()
    if kind:
        filters["kind"] = kind
    results = offers.search(
        query=filters["query"],
        kind=filters["kind"],
        category_id=filters["category_id"],
        format=filters["format"],
        level=filters["level"],
        availability_slot=filters["availability_slot"],
        initiative=filters["initiative"],
        sort=filters["sort"],
        viewer_id=g.user["id"] if g.user else None,
    )
    return render_template(
        "offers/list.html",
        page_title=page_title,
        heading=heading,
        offers=results,
        filters=filters,
        categories=categories.get_all(active_only=True),
        forced_kind=kind,
    )


@bp.route("/skills")
def index():
    """Browse every skill offer."""
    return _render_list("Разгледай умения", "Разгледай умения")


@bp.route("/find-teacher")
def find_teacher():
    """Find people who can teach something."""
    return _render_list(
        "Намери преподавател",
        "Намери преподавател",
        kind="teach",
    )


@bp.route("/find-student")
def find_student():
    """Find people who want to learn something."""
    return _render_list(
        "Намери ученик",
        "Намери ученик",
        kind="learn",
    )


@bp.route("/offers/<int:offer_id>")
def detail(offer_id):
    """One offer with the teacher and the request form."""
    offer = offers.get_by_id(offer_id, g.user["id"] if g.user else None)
    if not offer:
        abort(404)
    if offer["status"] == "removed" and not (
        g.user and (g.user["id"] == offer["user_id"] or g.user["is_admin"])
    ):
        abort(404)
    if offer["status"] == "active" and not (
        g.user and g.user["id"] == offer["user_id"]
    ):
        offers.increment_view(offer_id)

    owner = users.get_by_id(offer["user_id"])
    if owner["is_blocked"] and not (
        g.user and (g.user["id"] == owner["id"] or g.user["is_admin"])
    ):
        abort(404)
    ensure_profile_visible(owner)
    is_free = bool(offer["initiative"] or offer["credit_cost"] == 0)
    is_owner = bool(g.user and g.user["id"] == offer["user_id"])
    can_request = bool(
        g.user
        and not is_owner
        and offer["kind"] == "teach"
        and offer["status"] == "active"
        and (is_free or credits.balance(g.user["id"]) >= offer["credit_cost"])
    )
    minor_blocked = bool(
        g.user
        and g.user["is_minor"]
        and not offer["verified_adult"]
        and offer["format"] == "in_person"
    )
    if minor_blocked:
        can_request = False

    return render_template(
        "offers/detail.html",
        offer=offer,
        owner=owner,
        is_owner=is_owner,
        is_free=is_free,
        can_request=can_request,
        minor_blocked=minor_blocked,
        related=offers.related(offer, 3),
        default_date=(date.today() + timedelta(days=1)).isoformat(),
        reviews=reviews.for_user(offer["user_id"], limit=6),
    )


@bp.route("/offers/new", methods=("GET", "POST"))
@login_required
def new():
    """Publish a new skill offer."""
    default_kind = choice(request.args, "kind", ("teach", "learn"), "teach")
    if request.method == "POST":
        data, errors = validate_offer(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "offers/form.html",
                form=request.form,
                categories=categories.get_all(active_only=True),
                offer=None,
            )
        offer_id = offers.create(g.user["id"], data)
        flash("Обявата е публикувана.", "success")
        return redirect(url_for("offers.detail", offer_id=offer_id))

    return render_template(
        "offers/form.html",
        form={"kind": default_kind, "duration_minutes": 60, "credit_cost": 1},
        categories=categories.get_all(active_only=True),
        offer=None,
    )


@bp.route("/offers/<int:offer_id>/edit", methods=("GET", "POST"))
@login_required
def edit(offer_id):
    """Edit an offer. Only its author or an administrator may do this."""
    offer = offers.get_raw(offer_id)
    if not offer:
        abort(404)
    if offer["user_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    if request.method == "POST":
        data, errors = validate_offer(request.form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "offers/form.html",
                form=request.form,
                categories=categories.get_all(active_only=True),
                offer=offer,
            )
        offers.update(offer_id, data)
        flash("Обявата е обновена.", "success")
        return redirect(url_for("offers.detail", offer_id=offer_id))

    return render_template(
        "offers/form.html",
        form=offer,
        categories=categories.get_all(active_only=True),
        offer=offer,
    )


@bp.route("/offers/<int:offer_id>/delete", methods=("POST",))
@login_required
def delete(offer_id):
    """Delete an offer. Only its author or an administrator may do this."""
    offer = offers.get_raw(offer_id)
    if not offer:
        abort(404)
    if offer["user_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    offers.delete(offer_id)
    flash("Обявата е изтрита.", "success")
    return redirect(url_for("profiles.me"))


@bp.route("/offers/<int:offer_id>/request", methods=("POST",))
@login_required
def request_lesson(offer_id):
    """Ask a teacher for a lesson."""
    offer = offers.get_by_id(offer_id, g.user["id"])
    if not offer:
        abort(404)
    owner = users.get_by_id(offer["user_id"])
    if not owner or owner["is_blocked"]:
        abort(404)
    if offer["kind"] != "teach" or offer["status"] != "active":
        flash("Тази обява не приема заявки.", "error")
        return redirect(url_for("offers.detail", offer_id=offer_id))
    if offer["user_id"] == g.user["id"]:
        flash("Не можеш да изпратиш заявка към собствената си обява.", "error")
        return redirect(url_for("offers.detail", offer_id=offer_id))

    data, errors = validate_lesson_request(
        request.form, default_duration=offer["duration_minutes"]
    )
    if offer["format"] == "online":
        data["format"] = "online"
        data["place"] = ""
    elif offer["format"] == "in_person":
        data["format"] = "in_person"
        if not data["place"]:
            errors.append("Напиши публично място за срещата.")

    is_free = bool(offer["initiative"] or offer["credit_cost"] == 0)
    cost = 0 if is_free else offer["credit_cost"]
    if not is_free and credits.balance(g.user["id"]) < cost:
        errors.append("Нямаш достатъчно кредити за тази заявка.")
    if data["format"] == "in_person" and g.user["is_minor"]:
        if not offer["verified_adult"]:
            errors.append(
                "За присъствена среща с непълнолетен е нужен проверен доброволец."
            )
    if not messages.can_send(g.user["id"], offer["user_id"]):
        errors.append("Този участник не приема съобщения или заявки в момента.")

    if errors:
        for message in errors:
            flash(message, "error")
        return redirect(url_for("offers.detail", offer_id=offer_id))

    request_id = lesson_requests.create(
        offer_id,
        g.user["id"],
        offer["user_id"],
        {
            **data,
            "credit_cost": cost,
        },
    )
    thread_id = threads.get_or_create(g.user["id"], offer["user_id"])
    body = (
        f"Заявка за обучение „{offer['title']}“ на "
        f"{data['proposed_date']} в {data['proposed_time']}."
    )
    if data["message"]:
        body += f"\n\n{data['message']}"
    messages.create(
        thread_id,
        g.user["id"],
        body,
        is_system=True,
        request_id=request_id,
    )
    flash("Заявката е изпратена. Ще получиш отговор в съобщенията.", "success")
    return redirect(url_for("messages.thread", thread_id=thread_id))


@bp.route("/offers/<int:offer_id>/report", methods=("POST",))
@login_required
def report(offer_id):
    """Report an offer so an administrator can review it."""
    offer = offers.get_raw(offer_id)
    if not offer:
        abort(404)
    reason = choice(
        request.form,
        "reason",
        ("spam", "harassment", "fraud", "privacy", "safety", "other"),
        "",
    )
    if not reason:
        flash("Избери причина за доклада.", "error")
        return redirect(url_for("offers.detail", offer_id=offer_id))
    reports.create(
        g.user["id"],
        reason,
        text(request.form, "details", 1000),
        reported_user_id=offer["user_id"],
        reported_offer_id=offer_id,
    )
    flash("Докладът е изпратен.", "success")
    return redirect(url_for("offers.detail", offer_id=offer_id))
