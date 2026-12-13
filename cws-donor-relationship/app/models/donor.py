from datetime import datetime
from app.extensions import db

# Many-to-many: individual donors <-> interests
donor_interest = db.Table(
    "donor_interest",
    db.Column("individual_donor_id", db.Integer, db.ForeignKey("individual_donor.id"), primary_key=True),
    db.Column("interest_id", db.Integer, db.ForeignKey("interest.id"), primary_key=True),
)


class Interest(db.Model):
    __tablename__ = "interest"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.String(255))

    def __repr__(self):
        return f"<Interest {self.name}>"


class IndividualDonor(db.Model):
    __tablename__ = "individual_donor"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    city = db.Column(db.String(80))

    acquisition_source = db.Column(db.String(120))
    acquisition_date = db.Column(db.Date)

    relationship_status = db.Column(db.String(40), default="New")  # New, Active, Lapsed, Major Donor, Prospect

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    interests = db.relationship("Interest", secondary=donor_interest, backref="donors")

    donations = db.relationship("Donation", backref="individual_donor", lazy="dynamic",
                                 foreign_keys="Donation.individual_donor_id")
    interactions = db.relationship("Interaction", backref="individual_donor", lazy="dynamic",
                                    foreign_keys="Interaction.individual_donor_id")
    communications = db.relationship("Communication", backref="individual_donor", lazy="dynamic",
                                      foreign_keys="Communication.individual_donor_id")
    campaign_engagements = db.relationship("CampaignEngagement", backref="individual_donor", lazy="dynamic")
    event_attendances = db.relationship("EventAttendance", backref="individual_donor", lazy="dynamic",
                                         foreign_keys="EventAttendance.individual_donor_id")
    suggested_actions = db.relationship("SuggestedAction", backref="individual_donor", lazy="dynamic",
                                         foreign_keys="SuggestedAction.individual_donor_id")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def total_donated(self):
        return sum(d.amount for d in self.donations if d.status == "Completed")

    @property
    def last_donation(self):
        completed = [d for d in self.donations if d.status == "Completed"]
        if not completed:
            return None
        return max(completed, key=lambda d: d.donation_date)

    @property
    def last_contact(self):
        items = list(self.communications) + list(self.interactions)
        def sort_key(i):
            return getattr(i, "communication_date", None) or getattr(i, "interaction_date", None)
        items = [i for i in items if sort_key(i) is not None]
        if not items:
            return None
        return max(items, key=sort_key)

    def __repr__(self):
        return f"<IndividualDonor {self.full_name}>"
