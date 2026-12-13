from app.extensions import db


class Event(db.Model):
    __tablename__ = "event"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text)
    event_date = db.Column(db.Date)
    location = db.Column(db.String(160))
    event_type = db.Column(db.String(60))  # Talk, Fundraiser, Field Visit, Webinar

    attendances = db.relationship("EventAttendance", backref="event", lazy="dynamic")

    def __repr__(self):
        return f"<Event {self.name}>"


class EventAttendance(db.Model):
    __tablename__ = "event_attendance"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"), nullable=False)
    individual_donor_id = db.Column(db.Integer, db.ForeignKey("individual_donor.id"), nullable=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organisation.id"), nullable=True)

    attendance_status = db.Column(db.String(30), default="Registered")  # Registered, Attended, No-show
    registered_at = db.Column(db.Date)

    def __repr__(self):
        return f"<EventAttendance event={self.event_id}>"
