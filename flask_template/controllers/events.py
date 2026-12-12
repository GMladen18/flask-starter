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

from ..models import categories, events, groups, reports, users
from ..security import login_required
from .common import (
    choice,
    integer,
    text,
    valid_date,
    validate_event,
)

bp = Blueprint("events", __name__, url_prefix="/events")


def _clamp_group(form):
    group_id = integer(form, "group_id", 0) or None
    if not group_id:
        return None
    group = groups.get_by_id(group_id)
    if not group:
        return None
    if not g.user["is_admin"] and not groups.is_member(group_id, g.user["id"]):
        return None
    return group_id


@bp.route("/")
def index():
    """Upcoming public events with filters."""
    filters = {
        "category": integer(request.args, "category", 0) or None,
        "date": valid_date(request.args.get("date")) or "",
        "initiative": choice(
            request.args, "initiative", ("connected", "first", "local"), ""
        ),
        "q": text(request.args, "q", 100),
    }
    return render_template(
        "events/index.html",
        events=events.search(
            category_id=filters["category"],
            event_date=filters["date"],
            initiative=filters["initiative"],
            query=filters["q"],
        ),
        filters=filters,
        categories=categories.get_all(active_only=True),
    )


@bp.route("/new", methods=("GET", "POST"))
@login_required
def new():
    """Publish a free public workshop or meetup."""
    user_groups = groups.for_user(g.user["id"])
    if request.method == "POST":
        data, errors = validate_event(request.form)
        data["group_id"] = _clamp_group(request.form)
        data["is_free"] = True
        if g.user["is_minor"] and data["venue_type"] != "online":
            errors.append(
                "Непълнолетните могат да организират само онлайн събития. "
                "За присъствено събитие е нужен възрастен организатор."
            )
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "events/form.html",
                form=request.form,
                categories=categories.get_all(active_only=True),
                groups=user_groups,
                event=None,
            )
        event_id = events.create(g.user["id"], data)
        flash("Събитието е публикувано.", "success")
        return redirect(url_for("events.detail", event_id=event_id))

    return render_template(
        "events/form.html",
        form={
            "event_date": request.args.get("date", ""),
            "group_id": request.args.get("group", ""),
            "initiative": choice(
                request.args, "initiative", ("", "connected", "first", "local"), ""
            ),
            "capacity": 20,
            "venue_type": "public_space",
        },
        categories=categories.get_all(active_only=True),
        groups=user_groups,
        event=None,
    )


@bp.route("/<int:event_id>")
def detail(event_id):
    """One event with registration and participant list."""
    event = events.get_by_id(event_id)
    if not event:
        abort(404)
    organizer = users.get_by_id(event["organizer_id"])
    if (
        organizer
        and organizer["is_blocked"]
        and not (
            g.user and (g.user["id"] == event["organizer_id"] or g.user["is_admin"])
        )
    ):
        abort(404)
    registration = events.registration_for(event_id, g.user["id"]) if g.user else None
    can_edit = bool(
        g.user and (g.user["id"] == event["organizer_id"] or g.user["is_admin"])
    )
    return render_template(
        "events/detail.html",
        event=event,
        registration=registration,
        can_edit=can_edit,
        participants=events.registrations(event_id) if can_edit else [],
        is_full=event["registered_count"] >= event["capacity"],
    )


@bp.route("/<int:event_id>/register", methods=("POST",))
@login_required
def register(event_id):
    """Reserve a place at an event."""
    event = events.get_by_id(event_id)
    if not event:
        abort(404)
    result = events.register(event_id, g.user["id"])
    messages = {
        "ok": ("Местото е запазено. Ще се видим там!", "success"),
        "full": ("Няма свободни места за това събитие.", "error"),
        "past": ("Записването за това събитие е приключило.", "error"),
        "already": ("Вече си записан за това събитие.", "info"),
    }
    message, category = messages.get(result, ("Записването не е възможно.", "error"))
    flash(message, category)
    return redirect(url_for("events.detail", event_id=event_id))


@bp.route("/<int:event_id>/unregister", methods=("POST",))
@login_required
def unregister(event_id):
    """Give up a reserved place."""
    if events.unregister(event_id, g.user["id"]):
        flash("Записването е отменено.", "info")
    else:
        flash("Не беше записан за това събитие.", "error")
    return redirect(url_for("events.detail", event_id=event_id))


@bp.route("/<int:event_id>/edit", methods=("GET", "POST"))
@login_required
def edit(event_id):
    """Edit an event. Organizer or administrator only."""
    event = events.get_by_id(event_id)
    if not event:
        abort(404)
    if event["organizer_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    if request.method == "POST":
        data, errors = validate_event(request.form)
        data["group_id"] = _clamp_group(request.form)
        data["is_free"] = True
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "events/form.html",
                form=request.form,
                categories=categories.get_all(active_only=True),
                groups=groups.for_user(g.user["id"]),
                event=event,
            )
        events.update(event_id, data)
        flash("Събитието е обновено.", "success")
        return redirect(url_for("events.detail", event_id=event_id))

    return render_template(
        "events/form.html",
        form=event,
        categories=categories.get_all(active_only=True),
        groups=groups.for_user(g.user["id"]),
        event=event,
    )


@bp.route("/<int:event_id>/cancel", methods=("POST",))
@login_required
def cancel(event_id):
    """Cancel an event."""
    event = events.get_by_id(event_id)
    if not event:
        abort(404)
    if event["organizer_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    events.cancel(event_id)
    flash(
        "Събитието е отменено. Записаните участници ще го видят като отменено.",
        "success",
    )
    return redirect(url_for("events.detail", event_id=event_id))


@bp.route("/<int:event_id>/delete", methods=("POST",))
@login_required
def delete(event_id):
    """Delete an event."""
    event = events.get_by_id(event_id)
    if not event:
        abort(404)
    if event["organizer_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    events.delete(event_id)
    flash("Събитието е изтрито.", "success")
    return redirect(url_for("events.index"))


@bp.route("/<int:event_id>/report", methods=("POST",))
@login_required
def report(event_id):
    """Report an event to the administrators."""
    event = events.get_by_id(event_id)
    if not event:
        abort(404)
    reason = choice(
        request.form,
        "reason",
        ("spam", "harassment", "fraud", "privacy", "safety", "other"),
        "",
    )
    if not reason:
        flash("Избери причина за доклада.", "error")
        return redirect(url_for("events.detail", event_id=event_id))
    reports.create(
        g.user["id"],
        reason,
        text(request.form, "details", 1000),
        reported_user_id=event["organizer_id"],
        reported_event_id=event_id,
    )
    flash("Докладът е изпратен.", "success")
    return redirect(url_for("events.detail", event_id=event_id))
