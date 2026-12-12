from flask import (
    Blueprint,
    Response,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from ..models import events, initiative_requests, offers, reviews, stats, users
from ..security import is_safe_url

bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    """The public home page with real numbers and latest offers."""
    return render_template(
        "main/home.html",
        stats=stats.home_stats(),
        categories=stats.categories_with_counts(),
        latest_offers=offers.latest(6),
        upcoming_events=events.latest(3),
        recent_reviews=reviews.recent(3),
        connected_open=initiative_requests.count_by_initiative("connected"),
        first_open=initiative_requests.count_by_initiative("first"),
        local_open=initiative_requests.count_by_initiative("local"),
    )


@bp.route("/terms")
def terms():
    """Terms of use."""
    return render_template("main/terms.html")


@bp.route("/privacy")
def privacy():
    """Privacy policy."""
    return render_template("main/privacy.html")


@bp.route("/safety")
def safety():
    """Safety rules, including rules for minors and public meetings."""
    return render_template("main/safety.html")




@bp.route("/sw.js")
def service_worker():
    """Serve the service worker from the site root so it controls the app."""
    response = current_app.send_static_file("js/sw.js")
    response.headers["Content-Type"] = "application/javascript; charset=utf-8"
    response.headers["Service-Worker-Allowed"] = "/"
    response.headers["Cache-Control"] = "no-cache"
    return response


@bp.route("/offline")
def offline():
    """A neutral page shown when the installed app has no connection."""
    return render_template("main/offline.html")


@bp.route("/install")
def install():
    """Instructions for installing the site as a mobile app."""
    return render_template("main/install.html")


@bp.route("/robots.txt")
def robots():
    """Tell search engines what they may index."""
    sitemap = url_for("main.sitemap", _external=True)
    return Response(
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /messages/\n"
        "Disallow: /settings\n"
        "Disallow: /profile\n"
        "Disallow: /credits\n"
        "Disallow: /calendar\n"
        "Disallow: /requests\n"
        f"Sitemap: {sitemap}\n",
        mimetype="text/plain",
    )


@bp.route("/sitemap.xml")
def sitemap():
    """A compact sitemap for the public pages."""
    pages = (
        "main.home",
        "offers.index",
        "offers.find_teacher",
        "offers.find_student",
        "groups.index",
        "events.index",
        "initiatives.connected",
        "initiatives.first",
        "initiatives.local",
        "sign_language.index",
        "main.safety",
        "main.privacy",
        "main.terms",
        "auth.login",
        "auth.register",
    )
    urls = "".join(
        f"<url><loc>{url_for(endpoint, _external=True)}</loc></url>"
        for endpoint in pages
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{urls}</urlset>"
    )
    return Response(xml, mimetype="application/xml")


@bp.route("/simple")
def set_simple_mode():
    """Turn the simplified interface on or off for this browser."""
    if "simple_mode" in session:
        current = bool(session["simple_mode"])
    else:
        current = bool(g.user["simple_mode"]) if g.user else False
    session["simple_mode"] = not current
    if g.user:
        users.set_simple_mode(g.user["id"], session["simple_mode"])
    if session["simple_mode"]:
        flash("Опростеният режим е включен.", "info")
    else:
        flash("Опростеният режим е изключен.", "info")
    next_url = request.args.get("next", "")
    if is_safe_url(next_url):
        return redirect(next_url)
    return redirect(url_for("main.home"))


@bp.route("/text-size/<size>")
def set_text_size(size):
    """Remember a larger text size for this browser."""
    if size not in ("normal", "large", "xlarge"):
        return redirect(url_for("main.home"))
    session["text_size"] = size
    if g.user:
        users.set_text_size(g.user["id"], size)
    next_url = request.args.get("next", "")
    if is_safe_url(next_url):
        return redirect(next_url)
    return redirect(url_for("main.home"))
