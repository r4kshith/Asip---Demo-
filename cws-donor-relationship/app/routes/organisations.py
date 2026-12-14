from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.extensions import db
from app.models import Organisation, ORGANISATION_TYPES, SuggestedAction, Interest
from app.services.donor_service import filter_organisations
from app.services.timeline_service import build_organisation_timeline
from app.services import recommendation_service

bp = Blueprint("organisations", __name__, url_prefix="/organisations")


@bp.route("/")
def index():
    orgs = filter_organisations(request.args)
    statuses = ["New", "Active", "Lapsed", "Prospect"]
    return render_template(
        "organisations/index.html", organisations=orgs, org_types=ORGANISATION_TYPES,
        statuses=statuses,
        selected_type=request.args.get("type", ""),
        selected_status=request.args.get("status", ""),
        search=request.args.get("q", ""),
    )


@bp.route("/new", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        org = Organisation(
            name=request.form.get("name", "").strip(),
            organisation_type=request.form.get("organisation_type", "Other"),
            website=request.form.get("website", "").strip(),
            email=request.form.get("email", "").strip(),
            phone=request.form.get("phone", "").strip(),
            city=request.form.get("city", "").strip(),
            acquisition_source=request.form.get("acquisition_source", "").strip(),
            acquisition_date=date.fromisoformat(request.form["acquisition_date"]) if request.form.get("acquisition_date") else None,
            relationship_status=request.form.get("relationship_status", "New"),
        )
        org.interests = Interest.query.filter(Interest.id.in_(request.form.getlist("interests"))).all()
        if not org.name:
            flash("Organisation name is required.", "error")
            return render_template("organisations/create.html", org_types=ORGANISATION_TYPES, form=request.form, available_interests=Interest.query.order_by(Interest.name).all())

        db.session.add(org)
        db.session.commit()
        flash(f"{org.name} was added.", "success")
        return redirect(url_for("organisations.profile", org_id=org.id))

    return render_template("organisations/create.html", org_types=ORGANISATION_TYPES, form={}, available_interests=Interest.query.order_by(Interest.name).all())


@bp.route("/<int:org_id>")
def profile(org_id):
    org = Organisation.query.get_or_404(org_id)
    timeline = build_organisation_timeline(org)
    suggestions = recommendation_service.recommend_for_organisation(org)
    saved_actions = SuggestedAction.query.filter_by(organisation_id=org.id) \
        .order_by(SuggestedAction.created_at.desc()).all()
    return render_template(
        "organisations/profile.html", org=org, timeline=timeline,
        suggestions=suggestions, saved_actions=saved_actions,
    )


@bp.route("/<int:org_id>/edit", methods=["GET", "POST"])
def edit(org_id):
    org = Organisation.query.get_or_404(org_id)
    if request.method == "POST":
        org.name = request.form.get("name", "").strip()
        org.organisation_type = request.form.get("organisation_type", org.organisation_type)
        org.website = request.form.get("website", "").strip()
        org.email = request.form.get("email", "").strip()
        org.phone = request.form.get("phone", "").strip()
        org.city = request.form.get("city", "").strip()
        org.acquisition_source = request.form.get("acquisition_source", "").strip()
        org.acquisition_date = date.fromisoformat(request.form["acquisition_date"]) if request.form.get("acquisition_date") else None
        org.interests = Interest.query.filter(Interest.id.in_(request.form.getlist("interests"))).all()
        org.relationship_status = request.form.get("relationship_status", org.relationship_status)
        db.session.commit()
        flash(f"{org.name} was updated.", "success")
        return redirect(url_for("organisations.profile", org_id=org.id))
    return render_template("organisations/edit.html", org=org, org_types=ORGANISATION_TYPES, available_interests=Interest.query.order_by(Interest.name).all())


@bp.route("/<int:org_id>/suggestions/<action_type>", methods=["POST"])
def act_on_suggestion(org_id, action_type):
    org = Organisation.query.get_or_404(org_id)
    reason = request.form.get("reason", "")
    title = request.form.get("title", "Suggested action")
    status_map = {"review": "Reviewed", "dismiss": "Dismissed", "complete": "Completed"}
    status = status_map.get(action_type, "Reviewed")

    action = SuggestedAction(
        organisation_id=org.id, action_type=title, reason=reason,
        priority=request.form.get("priority", "Medium"), status=status,
    )
    db.session.add(action)
    db.session.commit()
    flash(f"Suggestion marked as {status}.", "success")
    return redirect(url_for("organisations.profile", org_id=org.id))
