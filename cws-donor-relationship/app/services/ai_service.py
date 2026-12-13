"""
AI service abstraction layer.

The current implementation is fully RULE-BASED / deterministic so the
prototype runs with zero external dependencies or API keys. It is
structured so that a real LLM (e.g. the Claude API) can be dropped in
later without changing any route or template code -- routes only ever
call `answer_question(...)` and `extract_call_notes(...)` below.

To connect a real provider later:
  1. Set AI_PROVIDER / AI_API_KEY / AI_MODEL in your .env file
     (see config.py and .env.example).
  2. Implement a `_call_llm(prompt)` function here that calls the
     provider's API.
  3. Swap the body of `answer_question` / `extract_call_notes` to
     build a prompt from the same donor/org context gathered below
     and call `_call_llm(prompt)` instead of the rule-based logic.

Because the rest of the application depends only on this module's
public functions, that swap is isolated to this single file.
"""
import re
from datetime import date, timedelta

from app.models import IndividualDonor, Organisation, Interest, SuggestedAction
from app.services import recommendation_service
from app.services.timeline_service import build_donor_timeline, build_organisation_timeline


def _find_donor_by_name(name_fragment):
    like = f"%{name_fragment}%"
    return IndividualDonor.query.filter(
        (IndividualDonor.first_name + " " + IndividualDonor.last_name).ilike(like)
    ).first()


def _find_org_by_name(name_fragment):
    like = f"%{name_fragment}%"
    return Organisation.query.filter(Organisation.name.ilike(like)).first()


def summarise_donor(donor):
    lines = []
    lines.append(f"{donor.full_name} ({donor.relationship_status}) from {donor.city or 'an unknown city'}.")
    if donor.acquisition_source:
        lines.append(f"First reached CWS via {donor.acquisition_source}"
                      + (f" on {donor.acquisition_date.strftime('%d %b %Y')}." if donor.acquisition_date else "."))
    if donor.interests:
        lines.append("Interested in: " + ", ".join(i.name for i in donor.interests) + ".")
    if donor.total_donated:
        lines.append(f"Has donated a total of Rs. {donor.total_donated:,.0f} across "
                      f"{donor.donations.count()} donation(s).")
    else:
        lines.append("Has not yet made a recorded donation.")
    if donor.last_contact:
        last_date = getattr(donor.last_contact, "communication_date", None) or \
                    getattr(donor.last_contact, "interaction_date", None)
        if last_date:
            lines.append(f"Last contact was on {last_date.strftime('%d %b %Y')}.")
    suggestions = recommendation_service.recommend_for_donor(donor)
    top = suggestions[0]
    lines.append(f"Suggested next step: {top[0]} ({top[1]})")
    return " ".join(lines)


def _answer_summarise(question):
    for donor in IndividualDonor.query.all():
        if donor.full_name.lower() in question.lower():
            return summarise_donor(donor), donor, None
    for org in Organisation.query.all():
        if org.name.lower() in question.lower():
            return f"{org.name} is a {org.organisation_type}. " \
                   f"Total funding to date: Rs. {org.total_funding:,.0f}. " \
                   f"Active grants: {len(org.active_grants)}.", None, org
    return None, None, None


def _answer_before_contacting(question):
    for donor in IndividualDonor.query.all():
        if donor.full_name.lower() in question.lower():
            suggestions = recommendation_service.recommend_for_donor(donor)
            parts = [summarise_donor(donor)]
            parts.append("Before reaching out, consider: " + "; ".join(
                f"{s[0]} - {s[1]}" for s in suggestions[:2]
            ))
            return " ".join(parts), donor, None
    return None, None, None


def _answer_interest_query(question):
    match = re.search(r"interested in ([a-zA-Z\- ]+)", question, re.IGNORECASE)
    if not match:
        return None
    fragment = match.group(1).strip().rstrip(".?")
    interest = Interest.query.filter(Interest.name.ilike(f"%{fragment}%")).first()
    if not interest:
        return None
    donors = interest.donors
    if not donors:
        return f"No donors currently recorded with an interest in {interest.name}.", None, None
    names = ", ".join(d.full_name for d in donors[:10])
    return f"{len(donors)} donor(s) interested in {interest.name}: {names}.", None, None


def _answer_followups_due(question):
    today = date.today()
    window = today + timedelta(days=14)
    actions = SuggestedAction.query.filter(
        SuggestedAction.status == "Pending",
        SuggestedAction.due_date != None,  # noqa: E711
        SuggestedAction.due_date <= window,
    ).order_by(SuggestedAction.due_date.asc()).limit(10).all()
    if not actions:
        return "There are no follow-ups due in the next 14 days.", None, None
    lines = []
    for a in actions:
        who = a.individual_donor.full_name if a.individual_donor else (
            a.organisation.name if a.organisation else "Unknown")
        due = a.due_date.strftime("%d %b %Y") if a.due_date else "no date"
        lines.append(f"{who}: {a.action_type} (due {due}, priority {a.priority})")
    return "Follow-ups due soon: " + " | ".join(lines), None, None


def answer_question(question):
    """
    Deterministic, rule-based question answering for the CWS Fundraising
    Assistant. Returns (answer_text, related_donor_or_none, related_org_or_none).
    """
    if not question or not question.strip():
        return "Please enter a question about a donor, organisation, or follow-ups.", None, None

    q = question.strip()

    if re.search(r"\bsummar", q, re.IGNORECASE):
        answer, donor, org = _answer_summarise(q)
        if answer:
            return answer, donor, org

    if re.search(r"before (contacting|reaching out|calling)", q, re.IGNORECASE) or \
       re.search(r"what should i know", q, re.IGNORECASE):
        answer, donor, org = _answer_before_contacting(q)
        if answer:
            return answer, donor, org

    if re.search(r"interested in", q, re.IGNORECASE):
        answer = _answer_interest_query(q)
        if answer:
            return answer

    if re.search(r"follow.?up", q, re.IGNORECASE) and re.search(r"due", q, re.IGNORECASE):
        return _answer_followups_due(q)

    # Fallback: try to detect any donor or organisation name mentioned
    for donor in IndividualDonor.query.all():
        if donor.full_name.lower() in q.lower():
            return summarise_donor(donor), donor, None
    for org in Organisation.query.all():
        if org.name.lower() in q.lower():
            return (f"{org.name} is a {org.organisation_type} with total funding of "
                     f"Rs. {org.total_funding:,.0f} and {len(org.active_grants)} active grant(s)."), None, org

    return ("I can help summarise a donor or organisation's relationship with CWS, list donors "
            "by interest, or show follow-ups due. Try asking, for example, "
            "\"Summarise Ananya Sharma's relationship with CWS.\""), None, None


# ---------------------------------------------------------------------------
# AI Call Notes extraction
# ---------------------------------------------------------------------------

INTEREST_KEYWORDS = {
    "elephant": "Elephant Conservation",
    "tiger": "Tiger Conservation",
    "rescue": "Wildlife Rescue",
    "habitat": "Habitat Protection",
    "education": "Education",
    "conflict": "Human-Wildlife Conflict",
}

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def _extract_name(notes):
    match = re.search(r"(?:spoke with|spoke to|called|met with|talked to)\s+([A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)?)", notes)
    if match:
        return match.group(1).strip()
    match = re.search(r"^([A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)?)", notes.strip())
    if match:
        return match.group(1).strip()
    return None


def _extract_interest(notes):
    lower = notes.lower()
    for kw, label in INTEREST_KEYWORDS.items():
        if kw in lower:
            return label
    return None


def _extract_request(notes):
    match = re.search(r"asked (?:us|him|her|them)? ?to send (?:the |us )?([a-zA-Z0-9 \-]+)", notes, re.IGNORECASE)
    if match:
        return match.group(1).strip().rstrip(".")
    match = re.search(r"requested (?:the |a )?([a-zA-Z0-9 \-]+)", notes, re.IGNORECASE)
    if match:
        return match.group(1).strip().rstrip(".")
    return None


def _extract_follow_up_date(notes):
    lower = notes.lower()
    today = date.today()

    for i, day_name in enumerate(WEEKDAYS):
        if day_name in lower:
            days_ahead = (i - today.weekday()) % 7
            if days_ahead == 0:
                days_ahead = 7
            if "next" in lower:
                days_ahead += 7 if days_ahead <= 7 else 0
            return today + timedelta(days=days_ahead)

    if "next week" in lower:
        return today + timedelta(days=7)
    if "tomorrow" in lower:
        return today + timedelta(days=1)

    return None


def extract_call_notes(notes):
    """
    Rule-based extraction of structured information from free-text call
    notes. Returns a dict with contact, interest, request, follow_up_date,
    and a suggested_action string.
    """
    notes = notes or ""
    contact = _extract_name(notes)
    interest = _extract_interest(notes)
    request = _extract_request(notes)
    follow_up_date = _extract_follow_up_date(notes)

    if request:
        suggested_action = f"Send {request}"
    elif interest:
        suggested_action = f"Share {interest.lower()} materials"
    else:
        suggested_action = "Log interaction and review for next steps"

    return {
        "contact": contact,
        "interest": interest,
        "request": request,
        "follow_up_date": follow_up_date,
        "suggested_action": suggested_action,
    }
