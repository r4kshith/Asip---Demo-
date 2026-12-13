from app.extensions import db


class Donation(db.Model):
    __tablename__ = "donation"

    id = db.Column(db.Integer, primary_key=True)
    individual_donor_id = db.Column(db.Integer, db.ForeignKey("individual_donor.id"), nullable=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organisation.id"), nullable=True)

    amount = db.Column(db.Float, nullable=False, default=0)
    currency = db.Column(db.String(10), default="INR")
    donation_date = db.Column(db.Date, nullable=False)
    payment_source = db.Column(db.String(60))  # Razorpay, Cheque, Bank Transfer, UPI, Cash
    campaign_id = db.Column(db.Integer, db.ForeignKey("campaign.id"), nullable=True)
    purpose = db.Column(db.String(160))
    status = db.Column(db.String(30), default="Completed")  # Completed, Pending, Failed, Refunded
    reference = db.Column(db.String(80))

    def __repr__(self):
        return f"<Donation {self.amount} {self.currency}>"
