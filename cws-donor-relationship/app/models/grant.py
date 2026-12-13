from app.extensions import db


class Grant(db.Model):
    __tablename__ = "grant"

    id = db.Column(db.Integer, primary_key=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organisation.id"), nullable=False)
    grant_name = db.Column(db.String(160), nullable=False)
    amount = db.Column(db.Float, default=0)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    grant_cycle = db.Column(db.String(60))  # Annual, One-time, Multi-year
    purpose = db.Column(db.String(255))
    status = db.Column(db.String(30), default="Active")  # Active, Closed, Proposed
    reporting_deadline = db.Column(db.Date)
    proposal_deadline = db.Column(db.Date)
    notes = db.Column(db.Text)

    def __repr__(self):
        return f"<Grant {self.grant_name}>"
