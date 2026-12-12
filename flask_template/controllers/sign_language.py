from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    session,
    url_for,
)

from ..sign_language_data import LESSONS, LESSONS_BY_SLUG

bp = Blueprint("sign_language", __name__, url_prefix="/sign-language")


def _completed():
    values = session.get("sign_completed", [])
    return set(values) if isinstance(values, list) else set()


def _lesson_context(lesson):
    lessons = LESSONS
    index = next(
        (
            position
            for position, item in enumerate(lessons)
            if item["slug"] == lesson["slug"]
        ),
        None,
    )
    previous_lesson = lessons[index - 1] if index else None
    next_lesson = (
        lessons[index + 1] if index is not None and index + 1 < len(lessons) else None
    )
    return {
        "lesson": lesson,
        "previous": previous_lesson,
        "next": next_lesson,
        "completed": _completed(),
        "lesson_number": index + 1 if index is not None else 0,
        "total_lessons": len(lessons),
    }


@bp.route("/")
def index():
    """The accessible sign-language course overview."""
    completed = _completed()
    progress = round(len(completed) / len(LESSONS) * 100) if LESSONS else 0
    return render_template(
        "sign_language/index.html",
        lessons=LESSONS,
        completed=completed,
        progress=progress,
    )


@bp.route("/<slug>")
def lesson(slug):
    """One sign-language lesson with video, captions, transcript and exercises."""
    data = LESSONS_BY_SLUG.get(slug)
    if not data:
        abort(404)
    return render_template("sign_language/lesson.html", **_lesson_context(data))


@bp.route("/<slug>/complete", methods=("POST",))
def complete(slug):
    """Remember a completed lesson for this browser session."""
    if slug not in LESSONS_BY_SLUG:
        abort(404)
    done = _completed()
    done.add(slug)
    session["sign_completed"] = sorted(done)
    flash("Урокът е отбелязан като завършен.", "success")
    lesson_data = LESSONS_BY_SLUG[slug]
    context = _lesson_context(lesson_data)
    if context["next"]:
        return redirect(url_for("sign_language.lesson", slug=context["next"]["slug"]))
    return redirect(url_for("sign_language.index"))


@bp.route("/reset", methods=("POST",))
def reset():
    """Clear the progress for this browser session."""
    session.pop("sign_completed", None)
    flash("Напредъкът в курса е изчистен.", "info")
    return redirect(url_for("sign_language.index"))
