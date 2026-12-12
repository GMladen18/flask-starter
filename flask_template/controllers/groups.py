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

from ..models import categories, events, groups
from ..security import login_required
from .common import category_id_or_none, text

bp = Blueprint("groups", __name__, url_prefix="/communities")


def _group_or_404(group_id):
    group = groups.get_by_id(group_id)
    if not group:
        abort(404)
    return group


@bp.route("/")
def index():
    """All interest groups."""
    return render_template(
        "groups/index.html",
        groups=groups.get_all(),
        my_groups=groups.for_user(g.user["id"]) if g.user else [],
    )


@bp.route("/new", methods=("GET", "POST"))
@login_required
def new():
    """Create an interest group."""
    if request.method == "POST":
        name = text(request.form, "name", 100)
        description = text(request.form, "description", 1500)
        meeting_info = text(request.form, "meeting_info", 300)
        category_id = category_id_or_none(request.form)
        if len(name) < 3 or len(description) < 10:
            flash("Напиши име и описание на общността.", "error")
            return render_template(
                "groups/form.html",
                form=request.form,
                categories=categories.get_all(active_only=True),
                group=None,
            )
        try:
            group_id = groups.create(
                g.user["id"], name, description, category_id, meeting_info
            )
        except Exception:
            flash("Общност с това име вече съществува.", "error")
            return render_template(
                "groups/form.html",
                form=request.form,
                categories=categories.get_all(active_only=True),
                group=None,
            )
        flash("Общността е създадена.", "success")
        return redirect(url_for("groups.detail", group_id=group_id))

    return render_template(
        "groups/form.html",
        form={},
        categories=categories.get_all(active_only=True),
        group=None,
    )


@bp.route("/<int:group_id>")
def detail(group_id):
    """One group with members and upcoming events."""
    group = _group_or_404(group_id)
    return render_template(
        "groups/detail.html",
        group=group,
        members=groups.members(group_id),
        group_events=events.for_group(group_id),
        is_member=bool(g.user and groups.is_member(group_id, g.user["id"])),
        can_edit=bool(
            g.user and (g.user["id"] == group["owner_id"] or g.user["is_admin"])
        ),
    )


@bp.route("/<int:group_id>/join", methods=("POST",))
@login_required
def join(group_id):
    """Join a group."""
    _group_or_404(group_id)
    groups.join(group_id, g.user["id"])
    flash("Присъедини се към общността.", "success")
    return redirect(url_for("groups.detail", group_id=group_id))


@bp.route("/<int:group_id>/leave", methods=("POST",))
@login_required
def leave(group_id):
    """Leave a group. The owner must delete it instead."""
    group = _group_or_404(group_id)
    if group["owner_id"] == g.user["id"]:
        flash("Собственикът не може да напусне общността. Може да я изтрие.", "error")
        return redirect(url_for("groups.detail", group_id=group_id))
    groups.leave(group_id, g.user["id"])
    flash("Напусна общността.", "info")
    return redirect(url_for("groups.detail", group_id=group_id))


@bp.route("/<int:group_id>/edit", methods=("GET", "POST"))
@login_required
def edit(group_id):
    """Edit a group. Owner or administrator only."""
    group = _group_or_404(group_id)
    if g.user["id"] != group["owner_id"] and not g.user["is_admin"]:
        abort(403)
    if request.method == "POST":
        name = text(request.form, "name", 100)
        description = text(request.form, "description", 1500)
        meeting_info = text(request.form, "meeting_info", 300)
        if len(name) < 3 or len(description) < 10:
            flash("Напиши име и описание на общността.", "error")
            return render_template(
                "groups/form.html",
                form=request.form,
                categories=categories.get_all(active_only=True),
                group=group,
            )
        else:
            try:
                groups.update(
                    group_id,
                    name,
                    description,
                    category_id_or_none(request.form),
                    meeting_info,
                )
            except Exception:
                flash("Общност с това име вече съществува.", "error")
            else:
                flash("Общността е обновена.", "success")
                return redirect(url_for("groups.detail", group_id=group_id))
    return render_template(
        "groups/form.html",
        form=group,
        categories=categories.get_all(active_only=True),
        group=group,
    )


@bp.route("/<int:group_id>/delete", methods=("POST",))
@login_required
def delete(group_id):
    """Delete a group. Owner or administrator only."""
    group = _group_or_404(group_id)
    if g.user["id"] != group["owner_id"] and not g.user["is_admin"]:
        abort(403)
    groups.delete(group_id)
    flash("Общността е изтрита.", "success")
    return redirect(url_for("groups.index"))
