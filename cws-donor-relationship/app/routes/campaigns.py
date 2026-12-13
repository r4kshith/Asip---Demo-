from flask import Blueprint, render_template

from app.models import Campaign

bp = Blueprint("campaigns", __name__, url_prefix="/campaigns")


@bp.route("/")
def index():
    campaigns = Campaign.query.order_by(Campaign.start_date.desc()).all()
    return render_template("campaigns/index.html", campaigns=campaigns)


@bp.route("/<int:campaign_id>")
def detail(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    engagements = campaign.engagements.all()
    donations = campaign.donations.all()
    return render_template("campaigns/detail.html", campaign=campaign,
                            engagements=engagements, donations=donations)
