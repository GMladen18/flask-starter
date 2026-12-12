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

from ..models import events, initiative_requests, mentors
from ..security import login_required
from .common import choice, http_url, text

bp = Blueprint("initiatives", __name__)

REQUEST_TYPES = {
    "connected": ("need_help", "volunteer", "organizer"),
    "first": ("mentee", "mentor", "feedback", "organizer"),
    "local": ("organizer", "volunteer"),
}


def _initiative_page(initiative):
    open_requests = initiative_requests.for_initiative(initiative, "open", limit=12)
    initiative_events = [
        event for event in events.search(initiative=initiative, limit=12)
    ]
    return open_requests, initiative_events


@bp.route("/connected-generations")
def connected():
    """Digital help for older people, with a simple request form."""
    requests, initiative_events = _initiative_page("connected")
    return render_template(
        "initiatives/connected.html",
        requests=requests,
        initiative_events=initiative_events,
        topics=__import__(
            "flask_template.labels", fromlist=["PRESET_TOPICS"]
        ).PRESET_TOPICS["connected"],
    )


@bp.route("/first-opportunity")
def first():
    """Mentoring and practical help for young people."""
    requests, initiative_events = _initiative_page("first")
    return render_template(
        "initiatives/first.html",
        requests=requests,
        initiative_events=initiative_events,
        mentors=mentors.list_mentors(verified_only=True),
        topics=__import__(
            "flask_template.labels", fromlist=["PRESET_TOPICS"]
        ).PRESET_TOPICS["first"],
    )


@bp.route("/meet-live")
def local():
    """Local free workshops and public meetings in Dobrich."""
    requests, initiative_events = _initiative_page("local")
    return render_template(
        "initiatives/local.html",
        requests=requests,
        initiative_events=initiative_events,
        topics=__import__(
            "flask_template.labels", fromlist=["PRESET_TOPICS"]
        ).PRESET_TOPICS["local"],
    )


@bp.route("/initiatives/<initiative>/request", methods=("POST",))
@login_required
def request_help(initiative):
    """Send a request inside one of the three public initiatives."""
    if initiative not in REQUEST_TYPES:
        abort(404)
    request_type = choice(request.form, "request_type", REQUEST_TYPES[initiative], "")
    topic = text(request.form, "topic", 160)
    details = text(request.form, "details", 2000)
    on_behalf_name = text(request.form, "on_behalf_name", 100)
    consent = bool(request.form.get("consent"))
    preferred_format = choice(
        request.form, "preferred_format", ("online", "in_person", "both"), "in_person"
    )
    availability = text(request.form, "availability", 300)
    attachment_url = http_url(request.form.get("attachment_url"))

    errors = []
    if not request_type:
        errors.append("Избери вид на заявката.")
    if len(topic) < 3:
        errors.append("Напиши тема или умение.")
    if on_behalf_name and not consent:
        errors.append("За заявка от името на друг човек е нужно неговото съгласие.")
    if on_behalf_name and g.user["is_minor"]:
        errors.append("Заявка от името на друг човек може да подаде само възрастен.")
    if errors:
        for message in errors:
            flash(message, "error")
        return redirect(url_for(f"initiatives.{initiative}"))

    initiative_requests.create(
        g.user["id"],
        {
            "initiative": initiative,
            "request_type": request_type,
            "on_behalf_name": on_behalf_name,
            "consent": consent,
            "topic": topic,
            "details": details,
            "preferred_format": preferred_format,
            "availability": availability,
            "attachment_url": attachment_url,
        },
    )
    flash("Заявката е изпратена. Ще се свържем с теб при възможност.", "success")
    return redirect(url_for(f"initiatives.{initiative}"))


@bp.route("/mentor", methods=("GET", "POST"))
@login_required
def mentor_profile():
    """Become a volunteer mentor or update a mentor profile."""
    if g.user["is_minor"]:
        flash("Менторският профил е само за пълнолетни доброволци.", "error")
        return redirect(url_for("initiatives.first"))
    current = mentors.get_by_user(g.user["id"])
    if request.method == "POST":
        headline = text(request.form, "headline", 160)
        experience = text(request.form, "experience", 1500)
        specialization = text(request.form, "specialization", 300)
        qualifications = text(request.form, "qualifications", 1000)
        availability = text(request.form, "availability", 300)
        if len(headline) < 5 or len(experience) < 20 or len(specialization) < 3:
            flash("Попълни специалност, кратко представяне и опит.", "error")
            return render_template(
                "initiatives/mentor_form.html",
                mentor=current,
                form=request.form,
            )
        else:
            mentors.upsert(
                g.user["id"],
                headline,
                experience,
                specialization,
                qualifications,
                availability,
            )
            flash(
                "Менторският профил е запазен. Администратор ще провери данните.",
                "success",
            )
            return redirect(url_for("initiatives.first"))
    return render_template(
        "initiatives/mentor_form.html",
        mentor=current,
        form=current or {},
    )
