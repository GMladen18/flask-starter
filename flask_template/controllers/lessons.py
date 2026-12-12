import calendar as calendar_module
from datetime import date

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

from ..formatting import MONTHS, WEEKDAYS, month_shift
from ..models import lesson_requests, lessons, messages, reviews, threads
from ..security import login_required
from .common import integer, text

bp = Blueprint("lessons", __name__)


def _notify(request_row, body, sender_id):
    thread_id = threads.get_or_create(
        request_row["requester_id"], request_row["teacher_id"]
    )
    if thread_id:
        messages.create(
            thread_id, sender_id, body, is_system=True, request_id=request_row["id"]
        )


@bp.route("/requests")
@login_required
def requests_list():
    """Lesson requests sent and received."""
    return render_template(
        "lessons/requests.html",
        requests=lesson_requests.list_for_user(g.user["id"]),
        pending=lesson_requests.pending_for_teacher(g.user["id"]),
    )


@bp.route("/requests/<int:request_id>/accept", methods=("POST",))
@login_required
def accept(request_id):
    """Accept a request and put the lesson in the calendar."""
    row = lesson_requests.get_by_id(request_id)
    if not row:
        abort(404)
    if row["teacher_id"] != g.user["id"]:
        abort(403)
    lesson_id = lesson_requests.accept(request_id, g.user["id"])
    if not lesson_id:
        flash("Заявката не може да бъде приета.", "error")
        return redirect(url_for("lessons.requests_list"))
    _notify(
        row,
        f"Заявката е приета. Обучението е на {row['proposed_date']} "
        f"в {row['proposed_time']}.",
        g.user["id"],
    )
    flash("Заявката е приета. Обучението е добавено в календара.", "success")
    return redirect(url_for("lessons.requests_list"))


@bp.route("/requests/<int:request_id>/decline", methods=("POST",))
@login_required
def decline(request_id):
    """Decline a request."""
    row = lesson_requests.get_by_id(request_id)
    if not row:
        abort(404)
    if row["teacher_id"] != g.user["id"]:
        abort(403)
    if lesson_requests.decline(request_id, g.user["id"]):
        _notify(row, "Заявката е отказана.", g.user["id"])
        flash("Заявката е отказана.", "success")
    else:
        flash("Заявката вече е обработена.", "error")
    return redirect(url_for("lessons.requests_list"))


@bp.route("/requests/<int:request_id>/cancel", methods=("POST",))
@login_required
def cancel_request(request_id):
    """Cancel a request that has not been accepted yet."""
    row = lesson_requests.get_by_id(request_id)
    if not row:
        abort(404)
    if row["requester_id"] != g.user["id"]:
        abort(403)
    if lesson_requests.cancel(request_id, g.user["id"]):
        _notify(row, "Заявката е отменена от ученика.", g.user["id"])
        flash("Заявката е отменена.", "success")
    else:
        flash("Заявката вече е обработена.", "error")
    return redirect(url_for("lessons.requests_list"))


@bp.route("/calendar")
@login_required
def calendar():
    """A month view of the person's confirmed lessons."""
    today = date.today()
    raw_month = request.args.get("month", "")
    try:
        year, month = (int(part) for part in raw_month.split("-", 1))
        if not (2000 <= year <= 2100 and 1 <= month <= 12):
            raise ValueError
    except (ValueError, TypeError):
        year, month = today.year, today.month

    first_day = date(year, month, 1)
    last_day = date(year, month, calendar_module.monthrange(year, month)[1])
    month_lessons = lessons.for_month(
        g.user["id"], first_day.isoformat(), last_day.isoformat()
    )
    by_day = {}
    for item in month_lessons:
        by_day.setdefault(item["lesson_date"], []).append(item)

    weeks = []
    for week in calendar_module.Calendar(firstweekday=0).monthdayscalendar(year, month):
        row = []
        for day_number in week:
            if not day_number:
                row.append(None)
                continue
            iso = date(year, month, day_number).isoformat()
            row.append(
                {
                    "day": day_number,
                    "iso": iso,
                    "is_today": iso == today.isoformat(),
                    "lessons": by_day.get(iso, []),
                }
            )
        weeks.append(row)

    prev_year, prev_month = month_shift(year, month, -1)
    next_year, next_month = month_shift(year, month, 1)
    return render_template(
        "lessons/calendar.html",
        calendar_weeks=weeks,
        weekdays=WEEKDAYS,
        month_name=MONTHS[month],
        year=year,
        month=month,
        month_label=f"{MONTHS[month]} {year}",
        prev_label=f"{prev_year}-{prev_month:02d}",
        next_label=f"{next_year}-{next_month:02d}",
        upcoming=lessons.upcoming(g.user["id"], limit=8),
        today=today.isoformat(),
    )


@bp.route("/lessons/<int:lesson_id>")
@login_required
def detail(lesson_id):
    """One lesson with actions and reviews."""
    lesson = lessons.get_by_id(lesson_id)
    if not lesson:
        abort(404)
    if not lessons.is_participant(lesson, g.user["id"]) and not g.user["is_admin"]:
        abort(403)
    is_teacher = lesson["teacher_id"] == g.user["id"]
    can_review = bool(
        lesson["status"] == "completed"
        and lessons.is_participant(lesson, g.user["id"])
        and not reviews.has_reviewed(lesson_id, g.user["id"])
    )
    return render_template(
        "lessons/detail.html",
        lesson=lesson,
        is_teacher=is_teacher,
        can_review=can_review,
        lesson_reviews=reviews.for_lesson(lesson_id),
        review_summary=reviews.summary(
            lesson["student_id"] if is_teacher else lesson["teacher_id"]
        ),
    )


@bp.route("/lessons/<int:lesson_id>/complete", methods=("POST",))
@login_required
def complete(lesson_id):
    """Mark a lesson as completed and move the credits."""
    lesson = lessons.get_by_id(lesson_id)
    if not lesson:
        abort(404)
    if lesson["teacher_id"] != g.user["id"]:
        abort(403)
    result = lessons.complete(lesson_id, g.user["id"])
    if result == "ok":
        thread_id = threads.get_or_create(lesson["teacher_id"], lesson["student_id"])
        if thread_id:
            messages.create(
                thread_id,
                g.user["id"],
                f"Обучението „{lesson['title']}“ е отбелязано като проведено.",
                is_system=True,
            )
        flash("Обучението е отбелязано като проведено.", "success")
    elif result == "no_credits":
        flash(
            "Ученикът няма достатъчно кредити. "
            "Кредитите не могат да станат отрицателни.",
            "error",
        )
    elif result == "too_early":
        flash(
            "Обучението още не е настъпило. Не може да бъде отбелязано като проведено.",
            "error",
        )
    else:
        flash("Обучението не може да бъде отбелязано като проведено.", "error")
    return redirect(url_for("lessons.detail", lesson_id=lesson_id))


@bp.route("/lessons/<int:lesson_id>/cancel", methods=("POST",))
@login_required
def cancel(lesson_id):
    """Cancel a confirmed lesson."""
    lesson = lessons.get_by_id(lesson_id)
    if not lesson:
        abort(404)
    if not lessons.is_participant(lesson, g.user["id"]):
        abort(403)
    if lessons.cancel(lesson_id, g.user["id"]):
        thread_id = threads.get_or_create(lesson["teacher_id"], lesson["student_id"])
        if thread_id:
            messages.create(
                thread_id,
                g.user["id"],
                f"Обучението „{lesson['title']}“ е отменено.",
                is_system=True,
            )
        flash("Обучението е отменено.", "success")
    else:
        flash("Обучението не може да бъде отменено.", "error")
    return redirect(url_for("lessons.detail", lesson_id=lesson_id))


@bp.route("/lessons/<int:lesson_id>/review", methods=("POST",))
@login_required
def review(lesson_id):
    """Leave a rating after a completed lesson."""
    lesson = lessons.get_by_id(lesson_id)
    if not lesson:
        abort(404)
    if not lessons.is_participant(lesson, g.user["id"]):
        abort(403)
    rating = integer(request.form, "rating", 0, 0, 5)
    comment = text(request.form, "comment", 1000)
    if rating < 1:
        flash("Избери оценка от 1 до 5 звезди.", "error")
        return redirect(url_for("lessons.detail", lesson_id=lesson_id))
    if reviews.create(lesson_id, g.user["id"], rating, comment):
        flash("Благодарим за отзива!", "success")
    else:
        flash("Отзивът не може да бъде добавен.", "error")
    return redirect(url_for("lessons.detail", lesson_id=lesson_id))
