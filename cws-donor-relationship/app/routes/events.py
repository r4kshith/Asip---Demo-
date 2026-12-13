from flask import Blueprint, render_template

from app.models import Event

bp = Blueprint("events", __name__, url_prefix="/events")


@bp.route("/")
def index():
    events = Event.query.order_by(Event.event_date.desc()).all()
    return render_template("events/index.html", events=events)


@bp.route("/<int:event_id>")
def detail(event_id):
    event = Event.query.get_or_404(event_id)
    attendances = event.attendances.all()
    return render_template("events/detail.html", event=event, attendances=attendances)
