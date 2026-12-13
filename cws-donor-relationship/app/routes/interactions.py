from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.extensions import db
from app.models import Interaction, IndividualDonor, Organisation, INTERACTION_TYPES

bp = Blueprint("interactions", __name__, url_prefix="/interactions")


@bp.route("/new", methods=["GET", "POST"])
def create():
    donors = IndividualDonor.query.order_by(IndividualDonor.first_name).all()
    orgs = Organisation.query.order_by(Organisation.name).all()

    prefill_donor_id = request.args.get("donor_id", type=int)
    prefill_org_id = request.args.get("org_id", type=int)

    if request.method == "POST":
        contact_type = request.form.get("contact_type")  # "donor" or "organisation"
        donor_id = request.form.get("donor_id") if contact_type == "donor" else None
        org_id = request.form.get("org_id") if contact_type == "organisation" else None

        interaction_date = request.form.get("interaction_date")
        follow_up_date = request.form.get("follow_up_date")

        if not donor_id and not org_id:
            flash("Please select a donor or an organisation.", "error")
            return render_template("interactions/create.html", donors=donors, orgs=orgs,
                                    interaction_types=INTERACTION_TYPES,
                                    prefill_donor_id=prefill_donor_id, prefill_org_id=prefill_org_id)

        interaction = Interaction(
            individual_donor_id=int(donor_id) if donor_id else None,
            organisation_id=int(org_id) if org_id else None,
            interaction_type=request.form.get("interaction_type", "Call"),
            interaction_date=datetime.strptime(interaction_date, "%Y-%m-%d").date() if interaction_date
                else datetime.utcnow().date(),
            summary=request.form.get("summary", "").strip(),
            notes=request.form.get("notes", "").strip(),
            next_step=request.form.get("next_step", "").strip(),
            follow_up_date=datetime.strptime(follow_up_date, "%Y-%m-%d").date() if follow_up_date else None,
        )
        db.session.add(interaction)
        db.session.commit()
        flash("Interaction saved to relationship history.", "success")

        if interaction.individual_donor_id:
            return redirect(url_for("donors.profile", donor_id=interaction.individual_donor_id))
        return redirect(url_for("organisations.profile", org_id=interaction.organisation_id))

    return render_template("interactions/create.html", donors=donors, orgs=orgs,
                            interaction_types=INTERACTION_TYPES,
                            prefill_donor_id=prefill_donor_id, prefill_org_id=prefill_org_id)


@bp.route("/<int:interaction_id>")
def detail(interaction_id):
    interaction = Interaction.query.get_or_404(interaction_id)
    return render_template("interactions/detail.html", interaction=interaction)
