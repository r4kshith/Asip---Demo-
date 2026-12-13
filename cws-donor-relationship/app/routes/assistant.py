from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.extensions import db
from app.models import IndividualDonor, Organisation, Interaction
from app.services import ai_service

bp = Blueprint("assistant", __name__, url_prefix="/assistant")

SAMPLE_QUESTIONS = [
    "Summarise Ananya Sharma's relationship with CWS.",
    "What should I know before contacting Rohan Kapoor?",
    "Show me donors interested in elephant conservation.",
    "What follow-ups are due?",
]


@bp.route("/", methods=["GET"])
def index():
    return render_template("assistant/index.html", sample_questions=SAMPLE_QUESTIONS,
                            question=None, answer=None, related_donor=None, related_org=None)


@bp.route("/ask", methods=["POST"])
def ask():
    question = request.form.get("question", "").strip()
    answer, donor, org = ai_service.answer_question(question)
    return render_template("assistant/index.html", sample_questions=SAMPLE_QUESTIONS,
                            question=question, answer=answer,
                            related_donor=donor, related_org=org)


@bp.route("/call-notes", methods=["GET"])
def call_notes():
    donors = IndividualDonor.query.order_by(IndividualDonor.first_name).all()
    orgs = Organisation.query.order_by(Organisation.name).all()
    return render_template("assistant/call_notes.html", donors=donors, orgs=orgs,
                            notes="", extracted=None, selected_donor_id=None, selected_org_id=None)


@bp.route("/call-notes/analyse", methods=["POST"])
def call_notes_analyse():
    donors = IndividualDonor.query.order_by(IndividualDonor.first_name).all()
    orgs = Organisation.query.order_by(Organisation.name).all()
    notes = request.form.get("notes", "")
    extracted = ai_service.extract_call_notes(notes)
    return render_template(
        "assistant/call_notes.html", donors=donors, orgs=orgs, notes=notes,
        extracted=extracted,
        selected_donor_id=request.form.get("donor_id", type=int),
        selected_org_id=request.form.get("org_id", type=int),
    )


@bp.route("/call-notes/save", methods=["POST"])
def call_notes_save():
    donor_id = request.form.get("donor_id", type=int)
    org_id = request.form.get("org_id", type=int)
    notes = request.form.get("notes", "")
    suggested_action = request.form.get("suggested_action", "")
    follow_up_date = request.form.get("follow_up_date")

    if not donor_id and not org_id:
        flash("Please select a donor or organisation before saving.", "error")
        return redirect(url_for("assistant.call_notes"))

    interaction = Interaction(
        individual_donor_id=donor_id or None,
        organisation_id=org_id or None,
        interaction_type="Call",
        interaction_date=datetime.utcnow().date(),
        summary="Call notes logged via AI Call Notes assistant",
        notes=notes,
        next_step=suggested_action,
        follow_up_date=datetime.strptime(follow_up_date, "%Y-%m-%d").date() if follow_up_date else None,
    )
    db.session.add(interaction)
    db.session.commit()
    flash("Call notes saved to relationship history.", "success")

    if donor_id:
        return redirect(url_for("donors.profile", donor_id=donor_id))
    return redirect(url_for("organisations.profile", org_id=org_id))
