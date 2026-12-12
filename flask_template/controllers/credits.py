from flask import Blueprint, g, render_template

from ..models import credits
from ..security import login_required

bp = Blueprint("credits", __name__)


@bp.route("/credits")
@login_required
def index():
    """Balance and the full credit history."""
    return render_template(
        "credits/index.html",
        balance=credits.balance(g.user["id"]),
        totals=credits.totals(g.user["id"]),
        transactions=credits.history(g.user["id"]),
    )
