from datetime import datetime
from app.extensions import db

INTERACTION_TYPES = ["Call", "Meeting", "Email", "Event", "WhatsApp", "Other"]


class Interaction(db.Model):
    __tablename__ = "interaction"

    id = db.Column(db.Integer, primary_key=True)
    individual_donor_id = db.Column(db.Integer, db.ForeignKey("individual_donor.id"), nullable=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organisation.id"), nullable=True)

    interaction_type = db.Column(db.String(40), default="Call")
    interaction_date = db.Column(db.Date, nullable=False)
    summary = db.Column(db.String(255))
    notes = db.Column(db.Text)
    next_step = db.Column(db.String(255))
    follow_up_date = db.Column(db.Date)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Interaction {self.interaction_type} on {self.interaction_date}>"


class Communication(db.Model):
    __tablename__ = "communication"

    id = db.Column(db.Integer, primary_key=True)
    individual_donor_id = db.Column(db.Integer, db.ForeignKey("individual_donor.id"), nullable=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organisation.id"), nullable=True)

    communication_type = db.Column(db.String(40), default="Email")  # Email, SMS, WhatsApp, Newsletter
    subject = db.Column(db.String(200))
    content_summary = db.Column(db.String(255))
    communication_date = db.Column(db.Date, nullable=False)
    direction = db.Column(db.String(20), default="Outbound")  # Outbound, Inbound
    status = db.Column(db.String(30), default="Sent")  # Sent, Opened, Clicked, Bounced, Received

    def __repr__(self):
        return f"<Communication {self.communication_type} on {self.communication_date}>"
