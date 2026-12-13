from datetime import datetime
from app.extensions import db


class SuggestedAction(db.Model):
    __tablename__ = "suggested_action"

    id = db.Column(db.Integer, primary_key=True)
    individual_donor_id = db.Column(db.Integer, db.ForeignKey("individual_donor.id"), nullable=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organisation.id"), nullable=True)

    action_type = db.Column(db.String(120), nullable=False)
    reason = db.Column(db.String(400), nullable=False)
    suggested_date = db.Column(db.Date)
    due_date = db.Column(db.Date)
    priority = db.Column(db.String(20), default="Medium")  # Low, Medium, High
    status = db.Column(db.String(20), default="Pending")  # Pending, Reviewed, Dismissed, Completed

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SuggestedAction {self.action_type}>"
