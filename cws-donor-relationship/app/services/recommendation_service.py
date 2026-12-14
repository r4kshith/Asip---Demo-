"""
Explainable, rule-based recommendation engine.

IMPORTANT: This service NEVER contacts a donor automatically. It only
produces a suggestion (action_type + reason) for a human fundraiser to
review, dismiss, or complete. Every suggestion includes the reasoning
behind it so the fundraiser can judge whether to act on it.
"""
from datetime import date, timedelta

TODAY = date.today()
RECENT_WINDOW_DAYS = 60
STALE_CONTACT_DAYS = 120


def _days_since(d):
    if not d:
        return None
    return (TODAY - d).days


def recommend_for_donor(donor):
    """Return a list of (action_type, reason, priority) suggestions for an individual donor."""
    suggestions = []

    last_donation = donor.last_donation
    days_since_donation = _days_since(last_donation.donation_date) if last_donation else None

    strong_engagement = any(
        eng.email_clicked for eng in donor.campaign_engagements
    )

    last_contact = donor.last_contact
    last_contact_date = None
    if last_contact:
        last_contact_date = getattr(last_contact, "communication_date", None) or \
                             getattr(last_contact, "interaction_date", None)
    days_since_contact = _days_since(last_contact_date)

    # Rule 1: recent donation + strong campaign engagement -> personalised impact update
    if days_since_donation is not None and days_since_donation <= RECENT_WINDOW_DAYS and strong_engagement:
        top_interest = donor.interests[0].name if donor.interests else "their area of interest"
        suggestions.append((
            f"Send a personalised {top_interest.lower()} impact update.",
            f"Donor has repeatedly engaged with {top_interest.lower()} content and made a recent "
            f"donation ({days_since_donation} days ago). "
            + ("No personal communication has been recorded since the last interaction."
               if days_since_contact is None or days_since_contact > 30 else
               "Reinforcing this engagement now can strengthen the relationship."),
            "High",
        ))

    # Rule 2: repeated engagement but no recent contact -> review for re-engagement
    if days_since_contact is not None and days_since_contact > STALE_CONTACT_DAYS:
        suggestions.append((
            "Review for re-engagement.",
            f"Donor has repeatedly engaged in the past but there has been no recorded contact "
            f"in {days_since_contact} days. A fundraiser should review and consider reaching out.",
            "Medium",
        ))
    elif last_contact_date is None and donor.donations.count() > 0:
        suggestions.append((
            "Review for re-engagement.",
            "Donor has made donations but no communication or interaction has ever been recorded.",
            "Medium",
        ))

    # Rule 3: lapsed relationship status
    if donor.relationship_status == "Lapsed":
        suggestions.append((
            "Reconnect with a relationship update.",
            "Donor's relationship status is marked as Lapsed. A thoughtful re-engagement "
            "touchpoint may help revive the relationship.",
            "Medium",
        ))

    # Rule 4: upcoming interaction follow-up date
    for inter in donor.interactions:
        if inter.follow_up_date and 0 <= (inter.follow_up_date - TODAY).days <= 14:
            suggestions.append((
                inter.next_step or "Follow up as previously agreed.",
                f"A follow-up was scheduled for {inter.follow_up_date.strftime('%d %b %Y')} "
                f"based on a prior {inter.interaction_type.lower()}.",
                "High",
            ))

    if not suggestions:
        suggestions.append((
            "No immediate action required.",
            "No strong engagement, donation, or follow-up signal currently warrants outreach.",
            "Low",
        ))

    return suggestions


def recommend_for_organisation(org):
    """Return a list of (action_type, reason, priority) suggestions for an organisation."""
    suggestions = []

    for grant in org.grants:
        if grant.status != "Active":
            continue
        if grant.reporting_deadline:
            days_to_deadline = (grant.reporting_deadline - TODAY).days
            if 0 <= days_to_deadline <= 45:
                suggestions.append((
                    "Prepare annual impact report.",
                    f"Reporting deadline for '{grant.grant_name}' is approaching "
                    f"({grant.reporting_deadline.strftime('%d %b %Y')}, in {days_to_deadline} days).",
                    "High",
                ))
        if grant.proposal_deadline:
            days_to_proposal = (grant.proposal_deadline - TODAY).days
            if 0 <= days_to_proposal <= 45:
                suggestions.append((
                    "Prepare and submit renewal proposal.",
                    f"Proposal deadline for '{grant.grant_name}' is approaching "
                    f"({grant.proposal_deadline.strftime('%d %b %Y')}, in {days_to_proposal} days).",
                    "High",
                ))

    last_contact = org.last_contact
    last_contact_date = None
    if last_contact:
        last_contact_date = getattr(last_contact, "communication_date", None) or \
                             getattr(last_contact, "interaction_date", None)
    days_since_contact = _days_since(last_contact_date)

    if days_since_contact is not None and days_since_contact > STALE_CONTACT_DAYS:
        suggestions.append((
            "Schedule a relationship check-in call.",
            f"No recorded contact with this organisation in {days_since_contact} days.",
            "Medium",
        ))

    if not suggestions:
        interest = org.interests[0].name if org.interests else "conservation priorities"
        suggestions.append((
            f"Share an institutional impact update on {interest.lower()}.",
            f"The organisation is interested in {interest.lower()}; review a recent programme update and choose a suitable contact before following up.",
            "Medium",
        ))

    return suggestions
