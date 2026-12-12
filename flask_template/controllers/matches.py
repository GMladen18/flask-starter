from flask import Blueprint, g, render_template

from ..models import matching, offers
from ..security import login_required

bp = Blueprint("matches", __name__)


@bp.route("/matches")
@login_required
def index():
    """Suggest people whose skills complement the signed-in person."""
    my_offers = offers.list_for_user(g.user["id"], include_removed=False)
    return render_template(
        "matches/index.html",
        matches=matching.for_user(g.user["id"]),
        my_offers=my_offers,
        teach_offers=[offer for offer in my_offers if offer["kind"] == "teach"],
        learn_offers=[offer for offer in my_offers if offer["kind"] == "learn"],
    )
