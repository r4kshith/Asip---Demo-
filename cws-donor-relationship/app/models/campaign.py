from app.extensions import db


class Campaign(db.Model):
    __tablename__ = "campaign"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    campaign_type = db.Column(db.String(60))  # e.g. Email, Social Media, Appeal, Year-End

    engagements = db.relationship("CampaignEngagement", backref="campaign", lazy="dynamic")
    donations = db.relationship("Donation", backref="campaign", lazy="dynamic")

    @property
    def total_raised(self):
        return sum(d.amount for d in self.donations if d.status == "Completed")

    @property
    def engaged_donor_count(self):
        return self.engagements.distinct(CampaignEngagement.individual_donor_id).count()

    def __repr__(self):
        return f"<Campaign {self.name}>"


class CampaignEngagement(db.Model):
    __tablename__ = "campaign_engagement"

    id = db.Column(db.Integer, primary_key=True)
    individual_donor_id = db.Column(db.Integer, db.ForeignKey("individual_donor.id"), nullable=False)
    campaign_id = db.Column(db.Integer, db.ForeignKey("campaign.id"), nullable=False)

    email_sent = db.Column(db.Boolean, default=False)
    email_opened = db.Column(db.Boolean, default=False)
    email_clicked = db.Column(db.Boolean, default=False)

    engagement_date = db.Column(db.Date)
    engagement_type = db.Column(db.String(60))  # Email Open, Email Click, Social Engagement, Donation Response

    def __repr__(self):
        return f"<CampaignEngagement donor={self.individual_donor_id} campaign={self.campaign_id}>"
