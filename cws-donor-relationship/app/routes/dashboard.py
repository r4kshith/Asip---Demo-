from datetime import date, timedelta
from flask import Blueprint, render_template, current_app

from app.models import (
    IndividualDonor, Organisation, Donation, SuggestedAction, Interaction, Communication
)

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def index():
    today = date.today()
    window_days = current_app.config.get("UPCOMING_WINDOW_DAYS", 14)
    window_end = today + timedelta(days=window_days)

    individual_count = IndividualDonor.query.count()
    organisation_count = Organisation.query.count()
    total_donations = sum(d.amount for d in Donation.query.filter_by(status="Completed").all())

    followups_due = SuggestedAction.query.filter(
        SuggestedAction.status == "Pending",
        SuggestedAction.due_date != None,  # noqa: E711
        SuggestedAction.due_date <= window_end,
    ).count()

    recent_donations = Donation.query.filter_by(status="Completed") \
        .order_by(Donation.donation_date.desc()).limit(6).all()

    recent_interactions = Interaction.query.order_by(Interaction.interaction_date.desc()).limit(5).all()
    recent_communications = Communication.query.order_by(Communication.communication_date.desc()).limit(5).all()

    recent_activity = []
    for i in recent_interactions:
        who = i.individual_donor.full_name if i.individual_donor else (
            i.organisation.name if i.organisation else "Unknown")
        recent_activity.append({"date": i.interaction_date, "text": f"{i.interaction_type} with {who}: {i.summary or ''}"})
    for c in recent_communications:
        who = c.individual_donor.full_name if c.individual_donor else (
            c.organisation.name if c.organisation else "Unknown")
        recent_activity.append({"date": c.communication_date, "text": f"{c.communication_type} to {who}: {c.subject or ''}"})
    recent_activity = [a for a in recent_activity if a["date"]]
    recent_activity.sort(key=lambda a: a["date"], reverse=True)
    recent_activity = recent_activity[:8]

    from app.models import Grant
    upcoming_deadlines = Grant.query.filter(
        Grant.status == "Active",
        Grant.reporting_deadline != None,  # noqa: E711
        Grant.reporting_deadline <= window_end,
        Grant.reporting_deadline >= today,
    ).order_by(Grant.reporting_deadline.asc()).limit(6).all()

    return render_template(
        "dashboard/index.html",
        individual_count=individual_count,
        organisation_count=organisation_count,
        total_donations=total_donations,
        followups_due=followups_due,
        recent_donations=recent_donations,
        recent_activity=recent_activity,
        upcoming_deadlines=upcoming_deadlines,
        window_days=window_days,
    )
