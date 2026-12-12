"""Sessions, CSRF protection and server-side permission checks."""

import secrets
from functools import wraps
from urllib.parse import urljoin, urlparse

from flask import (
    abort,
    current_app,
    flash,
    g,
    redirect,
    request,
    session,
    url_for,
)
from markupsafe import Markup

from .models import credits, threads, users


def _csrf_token():
    token = session.get("_csrf")
    if not token:
        token = secrets.token_hex(32)
        session["_csrf"] = token
    return token


def csrf_field():
    """Hidden input that every POST form includes."""
    return Markup(f'<input type="hidden" name="_csrf" value="{_csrf_token()}">')


def is_safe_url(target):
    """Only allow redirects back into this website."""
    if not target:
        return False
    reference = urlparse(request.host_url)
    test = urlparse(urljoin(request.host_url, target))
    return test.scheme in ("http", "https") and reference.netloc == test.netloc


def login_required(view):
    """Send guests to the login page, then back where they wanted to go."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Влез в профила си, за да продължиш.", "info")
            return redirect(url_for("auth.login", next=request.full_path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    """Only administrators may enter. This is checked on the server."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Влез в профила си, за да продължиш.", "info")
            return redirect(url_for("auth.login", next=request.full_path))
        if not g.user["is_admin"]:
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def init_app(app):
    """Load the signed-in person and protect every POST request."""

    @app.before_request
    def load_logged_in_user():
        user_id = session.get("user_id")
        g.user = users.get_by_id(user_id) if user_id else None
        if g.user is not None and g.user["is_blocked"]:
            session.clear()
            g.user = None
            flash("Този профил е блокиран. Свържи се с администратор.", "error")
            if request.endpoint != "auth.login":
                return redirect(url_for("auth.login"))
        g.user_balance = credits.balance(g.user["id"]) if g.user else 0
        g.unread_messages = threads.unread_total(g.user["id"]) if g.user else 0
        g.csrf_token = _csrf_token()
        return None

    @app.before_request
    def check_csrf():
        if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
            return None
        if not current_app.config.get("CSRF_ENABLED", True):
            return None
        sent = request.form.get("_csrf") or request.headers.get("X-CSRF-Token", "")
        expected = session.get("_csrf", "")
        if not sent or not expected or not secrets.compare_digest(sent, expected):
            abort(400, description="Липсва или е невалиден защитен код.")
        return None

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        response.headers.setdefault(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; "
            "img-src 'self' data: https:; "
            "style-src 'self' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "script-src 'self'; "
            "connect-src 'self'; "
            "frame-ancestors 'self'; "
            "base-uri 'self'; "
            "form-action 'self'",
        )
        return response

    @app.context_processor
    def inject_globals():
        user = g.get("user")
        if "simple_mode" in session:
            simple_mode = bool(session["simple_mode"])
        else:
            simple_mode = bool(user["simple_mode"]) if user else False
        text_size = session.get("text_size") or (
            user["text_size"] if user else "normal"
        )
        if text_size not in ("normal", "large", "xlarge"):
            text_size = "normal"
        return {
            "current_user": user,
            "current_balance": g.get("user_balance", 0),
            "unread_messages": g.get("unread_messages", 0),
            "csrf_field": csrf_field,
            "simple_mode": simple_mode,
            "text_size": text_size,
        }
