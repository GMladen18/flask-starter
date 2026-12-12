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

from ..models import blocks, messages, threads, users
from ..security import login_required
from .common import text

bp = Blueprint("messages", __name__, url_prefix="/messages")


@bp.route("/")
@login_required
def inbox():
    """All conversations of the signed-in person."""
    return render_template(
        "messages/index.html",
        conversations=threads.for_user(g.user["id"]),
    )


@bp.route("/<int:thread_id>")
@login_required
def thread(thread_id):
    """One conversation and its messages."""
    conversation = threads.get_by_id(thread_id)
    if not conversation or not threads.is_participant(conversation, g.user["id"]):
        abort(404)
    other_id = threads.other_user_id(conversation, g.user["id"])
    other = users.get_by_id(other_id)
    if not other:
        abort(404)
    threads.mark_read(thread_id, g.user["id"])
    return render_template(
        "messages/thread.html",
        conversation=conversation,
        messages=messages.for_thread(thread_id),
        other=other,
        can_send=messages.can_send(g.user["id"], other_id),
    )


@bp.route("/<int:thread_id>/send", methods=("POST",))
@login_required
def send(thread_id):
    """Add a message to a conversation."""
    conversation = threads.get_by_id(thread_id)
    if not conversation or not threads.is_participant(conversation, g.user["id"]):
        abort(404)
    other_id = threads.other_user_id(conversation, g.user["id"])
    if not messages.can_send(g.user["id"], other_id):
        flash(
            "Съобщението не може да бъде изпратено заради настройките за сигурност.",
            "error",
        )
        return redirect(url_for("messages.thread", thread_id=thread_id))
    body = text(request.form, "body", 4000)
    if not body:
        flash("Напиши съобщение.", "error")
    elif messages.create(thread_id, g.user["id"], body) is None:
        flash("Съобщението не е изпратено.", "error")
    return redirect(url_for("messages.thread", thread_id=thread_id))


@bp.route("/start", methods=("POST",))
@login_required
def start():
    """Start a conversation with another person."""
    try:
        other_id = int(request.form.get("user_id", "0"))
    except ValueError:
        abort(400)
    if other_id == g.user["id"]:
        abort(400)
    target = users.get_by_id(other_id)
    if not target:
        abort(404)
    if not messages.can_send(g.user["id"], other_id):
        flash(
            "Не можеш да започнеш разговор с този участник. "
            "Провери настройките за сигурност.",
            "error",
        )
        if blocks.is_blocked(g.user["id"], other_id) or blocks.is_blocked(
            other_id, g.user["id"]
        ):
            return redirect(url_for("main.home"))
        return redirect(url_for("profiles.detail", user_id=other_id))
    thread_id = threads.get_or_create(g.user["id"], other_id)
    body = text(request.form, "body", 4000)
    if body:
        messages.create(thread_id, g.user["id"], body)
    return redirect(url_for("messages.thread", thread_id=thread_id))
