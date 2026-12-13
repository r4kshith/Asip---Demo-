from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.extensions import db
from app.models import IndividualDonor, Interest, SuggestedAction
from app.services.donor_service import filter_donors
from app.services.timeline_service import build_donor_timeline
from app.services import recommendation_service

bp = Blueprint("donors", __name__, url_prefix="/donors")


@bp.route("/")
def index():
    donors = filter_donors(request.args)
    interests = Interest.query.order_by(Interest.name).all()
    statuses = ["New", "Active", "Lapsed", "Major Donor", "Prospect"]
    sources = sorted({d.acquisition_source for d in IndividualDonor.query.all() if d.acquisition_source})
    return render_template(
        "donors/index.html", donors=donors, interests=interests,
        statuses=statuses, sources=sources,
        selected_status=request.args.get("status", ""),
        selected_source=request.args.get("source", ""),
        selected_interest=request.args.get("interest", ""),
        search=request.args.get("q", ""),
    )


@bp.route("/new", methods=["GET", "POST"])
def create():
    interests = Interest.query.order_by(Interest.name).all()
    if request.method == "POST":
        donor = IndividualDonor(
            first_name=request.form.get("first_name", "").strip(),
            last_name=request.form.get("last_name", "").strip(),
            email=request.form.get("email", "").strip(),
            phone=request.form.get("phone", "").strip(),
            city=request.form.get("city", "").strip(),
            acquisition_source=request.form.get("acquisition_source", "").strip(),
            relationship_status=request.form.get("relationship_status", "New"),
        )
        acq_date = request.form.get("acquisition_date")
        if acq_date:
            donor.acquisition_date = datetime.strptime(acq_date, "%Y-%m-%d").date()

        selected_interest_ids = request.form.getlist("interests")
        if selected_interest_ids:
            donor.interests = Interest.query.filter(Interest.id.in_(selected_interest_ids)).all()

        if not donor.first_name or not donor.last_name:
            flash("First name and last name are required.", "error")
            return render_template("donors/create.html", interests=interests, form=request.form)

        db.session.add(donor)
        db.session.commit()
        flash(f"{donor.full_name} was added.", "success")
        return redirect(url_for("donors.profile", donor_id=donor.id))

    return render_template("donors/create.html", interests=interests, form={})


@bp.route("/<int:donor_id>")
def profile(donor_id):
    donor = IndividualDonor.query.get_or_404(donor_id)
    timeline = build_donor_timeline(donor)
    suggestions = recommendation_service.recommend_for_donor(donor)
    saved_actions = SuggestedAction.query.filter_by(individual_donor_id=donor.id) \
        .order_by(SuggestedAction.created_at.desc()).all()
    return render_template(
        "donors/profile.html", donor=donor, timeline=timeline,
        suggestions=suggestions, saved_actions=saved_actions,
    )


@bp.route("/<int:donor_id>/edit", methods=["GET", "POST"])
def edit(donor_id):
    donor = IndividualDonor.query.get_or_404(donor_id)
    interests = Interest.query.order_by(Interest.name).all()

    if request.method == "POST":
        donor.first_name = request.form.get("first_name", "").strip()
        donor.last_name = request.form.get("last_name", "").strip()
        donor.email = request.form.get("email", "").strip()
        donor.phone = request.form.get("phone", "").strip()
        donor.city = request.form.get("city", "").strip()
        donor.acquisition_source = request.form.get("acquisition_source", "").strip()
        donor.relationship_status = request.form.get("relationship_status", donor.relationship_status)

        acq_date = request.form.get("acquisition_date")
        if acq_date:
            donor.acquisition_date = datetime.strptime(acq_date, "%Y-%m-%d").date()

        selected_interest_ids = request.form.getlist("interests")
        donor.interests = Interest.query.filter(Interest.id.in_(selected_interest_ids)).all() \
            if selected_interest_ids else []

        db.session.commit()
        flash(f"{donor.full_name} was updated.", "success")
        return redirect(url_for("donors.profile", donor_id=donor.id))

    return render_template("donors/edit.html", donor=donor, interests=interests)


@bp.route("/<int:donor_id>/suggestions/<action_type>", methods=["POST"])
def act_on_suggestion(donor_id, action_type):
    """Save a computed suggestion as a persisted SuggestedAction with a given status."""
    donor = IndividualDonor.query.get_or_404(donor_id)
    reason = request.form.get("reason", "")
    title = request.form.get("title", "Suggested action")
    status_map = {"review": "Reviewed", "dismiss": "Dismissed", "complete": "Completed"}
    status = status_map.get(action_type, "Reviewed")

    action = SuggestedAction(
        individual_donor_id=donor.id, action_type=title, reason=reason,
        priority=request.form.get("priority", "Medium"), status=status,
    )
    db.session.add(action)
    db.session.commit()
    flash(f"Suggestion marked as {status}.", "success")
    return redirect(url_for("donors.profile", donor_id=donor.id))
