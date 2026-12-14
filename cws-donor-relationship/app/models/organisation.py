from datetime import datetime
from app.extensions import db
from app.models.donor import Interest

ORGANISATION_TYPES = ["Foundation", "Trust", "Corporate", "CSR", "Institution", "Other"]

organisation_interest = db.Table(
    "organisation_interest",
    db.Column("organisation_id", db.Integer, db.ForeignKey("organisation.id"), primary_key=True),
    db.Column("interest_id", db.Integer, db.ForeignKey("interest.id"), primary_key=True),
)


class Organisation(db.Model):
    __tablename__ = "organisation"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    organisation_type = db.Column(db.String(40), default="Other")
    website = db.Column(db.String(200))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    city = db.Column(db.String(80))

    acquisition_source = db.Column(db.String(120))
    acquisition_date = db.Column(db.Date)
    relationship_status = db.Column(db.String(40), default="New")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    contacts = db.relationship("OrganisationContact", backref="organisation", lazy="dynamic",
                                cascade="all, delete-orphan")
    donations = db.relationship("Donation", backref="organisation", lazy="dynamic",
                                 foreign_keys="Donation.organisation_id")
    grants = db.relationship("Grant", backref="organisation", lazy="dynamic")
    interactions = db.relationship("Interaction", backref="organisation", lazy="dynamic",
                                    foreign_keys="Interaction.organisation_id")
    communications = db.relationship("Communication", backref="organisation", lazy="dynamic",
                                      foreign_keys="Communication.organisation_id")
    event_attendances = db.relationship("EventAttendance", backref="organisation", lazy="dynamic",
                                         foreign_keys="EventAttendance.organisation_id")
    suggested_actions = db.relationship("SuggestedAction", backref="organisation", lazy="dynamic",
                                         foreign_keys="SuggestedAction.organisation_id")
    interests = db.relationship(Interest, secondary=organisation_interest, backref="organisations")

    @property
    def total_funding(self):
        donation_total = sum(d.amount for d in self.donations if d.status == "Completed")
        grant_total = sum(g.amount for g in self.grants)
        return donation_total + grant_total

    @property
    def active_grants(self):
        return [g for g in self.grants if g.status == "Active"]

    @property
    def primary_contact(self):
        for c in self.contacts:
            if c.is_primary:
                return c
        return self.contacts.first()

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
        return f"<Organisation {self.name}>"


class OrganisationContact(db.Model):
    __tablename__ = "organisation_contact"

    id = db.Column(db.Integer, primary_key=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organisation.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    designation = db.Column(db.String(120))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    is_primary = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<OrganisationContact {self.name}>"
