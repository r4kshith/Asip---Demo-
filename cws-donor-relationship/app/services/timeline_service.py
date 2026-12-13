"""
Builds a unified, chronologically-sorted relationship timeline for an
individual donor or organisation, pulling from every scattered record
type (donations, campaign engagement, events, communications,
interactions) into ONE list of timeline events.

This is the core piece that demonstrates the "scattered records ->
unified relationship history" concept the prototype is built around.
"""
from datetime import date


def _event(kind, icon, title, detail, event_date, extra=None):
    return {
        "kind": kind,          # donation | campaign | event | communication | interaction | acquisition
        "icon": icon,          # bootstrap-icons class suffix
        "title": title,
        "detail": detail,
        "date": event_date,
        "extra": extra or {},
    }


def build_donor_timeline(donor):
    events = []

    if donor.acquisition_date:
        events.append(_event(
            "acquisition", "bi-flag", "First contact / acquired",
            f"Acquired via {donor.acquisition_source or 'unknown source'}",
            donor.acquisition_date,
        ))

    for donation in donor.donations:
        events.append(_event(
            "donation", "bi-cash-coin",
            f"Donation of {donation.amount:,.0f} {donation.currency}",
            f"{donation.purpose or 'General fund'} - via {donation.payment_source or 'unknown'} "
            f"({donation.status})",
            donation.donation_date,
            extra={"campaign": donation.campaign.name if donation.campaign else None},
        ))

    for eng in donor.campaign_engagements:
        events.append(_event(
            "campaign", "bi-megaphone",
            f"Campaign engagement: {eng.campaign.name if eng.campaign else 'Campaign'}",
            eng.engagement_type or "Engaged with campaign",
            eng.engagement_date,
        ))

    for att in donor.event_attendances:
        events.append(_event(
            "event", "bi-calendar-event",
            f"Event: {att.event.name if att.event else 'Event'}",
            f"Status: {att.attendance_status}",
            att.registered_at,
        ))

    for comm in donor.communications:
        events.append(_event(
            "communication", "bi-envelope",
            comm.subject or f"{comm.communication_type} communication",
            f"{comm.communication_type} - {comm.direction} - {comm.status}",
            comm.communication_date,
        ))

    for inter in donor.interactions:
        events.append(_event(
            "interaction", "bi-chat-dots",
            f"{inter.interaction_type}: {inter.summary or 'Interaction recorded'}",
            inter.notes or "",
            inter.interaction_date,
            extra={"next_step": inter.next_step, "follow_up_date": inter.follow_up_date},
        ))

    events = [e for e in events if e["date"] is not None]
    events.sort(key=lambda e: e["date"], reverse=True)
    return events


def build_organisation_timeline(org):
    events = []

    for donation in org.donations:
        events.append(_event(
            "donation", "bi-cash-coin",
            f"Donation of {donation.amount:,.0f} {donation.currency}",
            f"{donation.purpose or 'General fund'} ({donation.status})",
            donation.donation_date,
        ))

    for grant in org.grants:
        if grant.start_date:
            events.append(_event(
                "grant", "bi-award",
                f"Grant started: {grant.grant_name}",
                f"{grant.amount:,.0f} INR - {grant.purpose or ''}",
                grant.start_date,
            ))

    for att in org.event_attendances:
        events.append(_event(
            "event", "bi-calendar-event",
            f"Event: {att.event.name if att.event else 'Event'}",
            f"Status: {att.attendance_status}",
            att.registered_at,
        ))

    for comm in org.communications:
        events.append(_event(
            "communication", "bi-envelope",
            comm.subject or f"{comm.communication_type} communication",
            f"{comm.communication_type} - {comm.direction} - {comm.status}",
            comm.communication_date,
        ))

    for inter in org.interactions:
        events.append(_event(
            "interaction", "bi-chat-dots",
            f"{inter.interaction_type}: {inter.summary or 'Interaction recorded'}",
            inter.notes or "",
            inter.interaction_date,
            extra={"next_step": inter.next_step, "follow_up_date": inter.follow_up_date},
        ))

    events = [e for e in events if e["date"] is not None]
    events.sort(key=lambda e: e["date"], reverse=True)
    return events
