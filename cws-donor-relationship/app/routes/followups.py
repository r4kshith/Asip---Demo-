from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.extensions import db
from app.models import SuggestedAction

bp = Blueprint("followups", __name__, url_prefix="/follow-ups")


@bp.route("/")
def index():
    today = date.today()
    all_actions = SuggestedAction.query.order_by(SuggestedAction.due_date.asc()).all()

    due_today = [a for a in all_actions if a.status == "Pending" and a.due_date == today]
    upcoming = [a for a in all_actions if a.status == "Pending" and a.due_date and a.due_date > today]
    overdue = [a for a in all_actions if a.status == "Pending" and a.due_date and a.due_date < today]
    completed = [a for a in all_actions if a.status in ("Completed", "Dismissed", "Reviewed")]

    return render_template(
        "followups/index.html", due_today=due_today, upcoming=upcoming,
        overdue=overdue, completed=completed,
    )


@bp.route("/<int:action_id>/complete", methods=["POST"])
def complete(action_id):
    action = SuggestedAction.query.get_or_404(action_id)
    action.status = "Completed"
    db.session.commit()
    flash("Marked as complete.", "success")
    return redirect(url_for("followups.index"))


@bp.route("/<int:action_id>/dismiss", methods=["POST"])
def dismiss(action_id):
    action = SuggestedAction.query.get_or_404(action_id)
    action.status = "Dismissed"
    db.session.commit()
    flash("Follow-up dismissed.", "success")
    return redirect(url_for("followups.index"))
