"""
Seed script for the CWS Donor Relationship Management prototype.

Generates realistic-looking DUMMY data only. No real donor information
is used anywhere in this file. Run automatically on first launch (see
run.py) or manually with `python -m app.utils.seed_data` style calls
inside a shell.
"""
import random
from datetime import date, timedelta, datetime

from app.extensions import db
from app.models import (
    IndividualDonor, Interest, Organisation, OrganisationContact,
    Donation, Campaign, CampaignEngagement, Event, EventAttendance,
    Grant, Interaction, Communication, SuggestedAction,
)

random.seed(42)
TODAY = date.today()


def _d(days_offset):
    """Return a date offset from today (negative = past, positive = future)."""
    return TODAY + timedelta(days=days_offset)


FIRST_NAMES = [
    "Ananya", "Rahul", "Priya", "Arjun", "Meera", "Kabir", "Sneha", "Vikram",
    "Divya", "Rohan", "Ishita", "Aditya", "Kavya", "Nikhil", "Pooja", "Siddharth",
    "Anjali", "Karan", "Ritu", "Varun", "Neha", "Aman", "Shreya", "Manish",
    "Deepika", "Suresh", "Lakshmi", "Ravi", "Tanvi", "Harish",
]
LAST_NAMES = [
    "Sharma", "Mehta", "Iyer", "Reddy", "Nair", "Kapoor", "Gupta", "Rao",
    "Menon", "Bhatt", "Chawla", "Verma", "Pillai", "Joshi", "Desai",
    "Malhotra", "Kulkarni", "Chatterjee", "Bose", "Agarwal",
]
CITIES = ["Bengaluru", "Mumbai", "Delhi", "Chennai", "Pune", "Hyderabad", "Kolkata", "Mysuru"]
ACQUISITION_SOURCES = [
    "Instagram Campaign", "Website Donation Form", "Wildlife Awareness Talk",
    "Referral", "Facebook Ad", "Year-End Appeal Email", "Corporate Volunteering Day",
    "Newsletter Signup",
]
RELATIONSHIP_STATUSES = ["New", "Active", "Lapsed", "Major Donor", "Prospect"]
PAYMENT_SOURCES = ["Razorpay", "Bank Transfer", "UPI", "Cheque", "Cash"]


def seed_interests():
    names = [
        ("Elephant Conservation", "Protecting elephant corridors and reducing human-elephant conflict"),
        ("Tiger Conservation", "Tiger habitat protection and anti-poaching support"),
        ("Wildlife Rescue", "Emergency rescue and rehabilitation of injured wildlife"),
        ("Habitat Protection", "Preserving and restoring critical wildlife habitats"),
        ("Education", "Conservation education and awareness programmes"),
        ("Human-Wildlife Conflict", "Mitigation strategies for communities near wildlife corridors"),
    ]
    interests = []
    for name, desc in names:
        i = Interest(name=name, description=desc)
        db.session.add(i)
        interests.append(i)
    db.session.flush()
    return interests


def seed_campaigns():
    campaigns_def = [
        ("Elephant Conservation 2026", "Email + social appeal to fund elephant corridor protection",
         -60, 30, "Appeal"),
        ("Tiger Guardians Drive", "Recurring giving drive for tiger habitat rangers", -120, -30, "Recurring Giving"),
        ("Year-End Giving 2025", "Annual December fundraising appeal", -300, -270, "Year-End Appeal"),
        ("Wildlife Rescue Emergency Fund", "Rapid response fund for rescue operations", -200, -150, "Emergency Appeal"),
        ("Monsoon Habitat Restoration", "Planting and habitat restoration during monsoon", -90, -40, "Programme"),
        ("Human-Wildlife Conflict Helpline", "Funding for conflict mitigation helpline", -45, 15, "Programme"),
        ("Education for Forest Communities", "School conservation education kits", -180, -140, "Programme"),
        ("CWS 30th Anniversary Campaign", "Milestone anniversary fundraising campaign", -20, 40, "Milestone"),
    ]
    campaigns = []
    for name, desc, start_off, end_off, ctype in campaigns_def:
        c = Campaign(name=name, description=desc, start_date=_d(start_off),
                     end_date=_d(end_off), campaign_type=ctype)
        db.session.add(c)
        campaigns.append(c)
    db.session.flush()
    return campaigns


def seed_events():
    events_def = [
        ("Wildlife Awareness Talk", "Public talk on elephant corridors in Karnataka", -75, "Bengaluru", "Talk"),
        ("CWS Annual Fundraiser Gala", "Flagship annual fundraising dinner", -200, "Bengaluru", "Fundraiser"),
        ("Field Visit: Bandipur Reserve", "Donor field visit to Bandipur Tiger Reserve", -50, "Bandipur", "Field Visit"),
        ("Conservation Webinar Series: Tigers", "Online webinar on tiger conservation science", -20, "Online", "Webinar"),
        ("Corporate CSR Partners Meet", "Meet and greet for CSR/corporate partners", -10, "Bengaluru", "Fundraiser"),
        ("Wildlife Photography Exhibit", "Fundraising exhibit of wildlife photography", 20, "Mumbai", "Fundraiser"),
    ]
    events = []
    for name, desc, off, loc, etype in events_def:
        e = Event(name=name, description=desc, event_date=_d(off), location=loc, event_type=etype)
        db.session.add(e)
        events.append(e)
    db.session.flush()
    return events


def seed_organisations(interests):
    orgs_def = [
        ("ABC Foundation", "Foundation", "Rahul Mehta", "Programme Director", "Referral from a conservation partner", -520, ["Tiger Conservation", "Habitat Protection"]),
        ("Nilgiri Corporate Trust", "Trust", "Sunita Rao", "Trustee", "Grant application", -540, ["Elephant Conservation", "Habitat Protection"]),
        ("Greenleaf CSR Initiatives", "CSR", "Vikram Nair", "CSR Head", "CSR outreach meeting", -530, ["Education", "Wildlife Rescue"]),
        ("Bengaluru Institute of Sciences", "Institution", "Dr. Kavita Iyer", "Dean of Research", "Research partnership referral", -560, ["Tiger Conservation", "Education"]),
        ("Wildstream Corporate Pvt Ltd", "Corporate", "Anil Kapoor", "Sustainability Manager", "Corporate volunteering introduction", -550, ["Habitat Protection", "Human-Wildlife Conflict"]),
        ("Sahyadri Trust", "Trust", "Meena Joshi", "Managing Trustee", "Referral from a conservation partner", -525, ["Wildlife Rescue", "Habitat Protection"]),
        ("Horizon Foundation", "Foundation", "Arvind Bhatt", "Programme Officer", "Grant application", -570, ["Education", "Human-Wildlife Conflict"]),
        ("EverGreen CSR Council", "CSR", "Priyanka Menon", "CSR Lead", "CSR outreach meeting", -515, ["Elephant Conservation", "Education"]),
    ]
    orgs = []
    interest_by_name = {interest.name: interest for interest in interests}
    for name, otype, contact_name, designation, source, acquisition_offset, interest_names in orgs_def:
        o = Organisation(
            name=name, organisation_type=otype, website=f"https://www.{name.split()[0].lower()}.org",
            email=f"info@{name.split()[0].lower()}.org", phone=f"080-4{random.randint(100000,999999)}",
            city=random.choice(CITIES), acquisition_source=source,
            acquisition_date=_d(acquisition_offset),
            relationship_status=random.choice(["Active", "Active", "New", "Prospect"]),
        )
        db.session.add(o)
        db.session.flush()
        o.interests = [interest_by_name[name] for name in interest_names]

        contact = OrganisationContact(
            organisation_id=o.id, name=contact_name, designation=designation,
            email=f"{contact_name.split()[0].lower()}@{name.split()[0].lower()}.org",
            phone=f"9{random.randint(100000000,999999999)}", is_primary=True,
        )
        db.session.add(contact)

        secondary = OrganisationContact(
            organisation_id=o.id, name=f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            designation="Programme Coordinator",
            email=f"coordinator@{name.split()[0].lower()}.org",
            phone=f"9{random.randint(100000000,999999999)}", is_primary=False,
        )
        db.session.add(secondary)

        orgs.append(o)
    db.session.flush()
    return orgs


def seed_grants(orgs):
    abc = next(o for o in orgs if o.name == "ABC Foundation")
    grants = []

    g1 = Grant(
        organisation_id=abc.id, grant_name="Tiger Conservation Grant",
        amount=1500000, start_date=_d(-300), end_date=_d(65),
        grant_cycle="Annual", purpose="Ranger support and anti-poaching patrols in tiger reserves",
        status="Active", reporting_deadline=_d(12), proposal_deadline=_d(90),
        notes="Flagship multi-year grant. Reporting deadline approaching soon.",
    )
    db.session.add(g1)
    grants.append(g1)

    grant_defs = [
        ("Habitat Restoration Grant", 800000, -400, -30, "One-time", "Corridor restoration", "Closed", -60, None),
        ("Elephant Corridor Support", 950000, -200, 160, "Multi-year", "Elephant corridor land protection", "Active", 40, None),
        ("Rescue Operations Grant", 350000, -150, 30, "Annual", "Wildlife rescue vehicle and equipment", "Active", 20, None),
        ("Education Outreach Grant", 250000, -180, -10, "One-time", "School conservation kits", "Closed", -20, None),
        ("Community Conflict Mitigation Grant", 600000, -90, 120, "Annual", "Human-wildlife conflict helpline", "Active", 55, None),
        ("Research Fellowship Grant", 400000, -60, 300, "Multi-year", "Field research fellowships", "Active", 200, 5),
        ("Anniversary Programme Grant", 1200000, -20, 340, "One-time", "30th anniversary programme funding", "Proposed", None, 10),
        ("Rapid Response Fund", 300000, -220, -60, "One-time", "Emergency rescue rapid response", "Closed", -80, None),
        ("Mangrove Habitat Grant", 500000, -30, 330, "Annual", "Coastal mangrove habitat protection", "Active", 260, None),
    ]
    other_orgs = [o for o in orgs if o.name != "ABC Foundation"]
    for i, (name, amount, start_off, end_off, cycle, purpose, status, report_off, proposal_off) in enumerate(grant_defs):
        org = other_orgs[i % len(other_orgs)]
        g = Grant(
            organisation_id=org.id, grant_name=name, amount=amount,
            start_date=_d(start_off), end_date=_d(end_off), grant_cycle=cycle,
            purpose=purpose, status=status,
            reporting_deadline=_d(report_off) if report_off is not None else None,
            proposal_deadline=_d(proposal_off) if proposal_off is not None else None,
            notes="",
        )
        db.session.add(g)
        grants.append(g)
    db.session.flush()
    return grants


def _make_donor(first, last, source, days_ago_acquired, status, interest_list, city=None):
    donor = IndividualDonor(
        first_name=first, last_name=last,
        email=f"{first.lower()}.{last.lower()}@example.com",
        phone=f"9{random.randint(100000000,999999999)}",
        city=city or random.choice(CITIES),
        acquisition_source=source,
        acquisition_date=_d(-days_ago_acquired),
        relationship_status=status,
    )
    donor.interests = interest_list
    db.session.add(donor)
    db.session.flush()
    return donor


def seed_donors(interests):
    interest_by_name = {i.name: i for i in interests}
    donors = []

    # --- Rich, hand-crafted "hero" donors (at least 5 with full history) ---

    ananya = _make_donor(
        "Ananya", "Sharma", "Instagram Campaign", 220, "Active",
        [interest_by_name["Elephant Conservation"], interest_by_name["Habitat Protection"]],
        city="Bengaluru",
    )
    donors.append(ananya)

    rohan = _make_donor(
        "Rohan", "Kapoor", "Wildlife Awareness Talk", 400, "Major Donor",
        [interest_by_name["Tiger Conservation"], interest_by_name["Wildlife Rescue"]],
        city="Mumbai",
    )
    donors.append(rohan)

    priya = _make_donor(
        "Priya", "Nair", "Website Donation Form", 150, "Active",
        [interest_by_name["Wildlife Rescue"], interest_by_name["Education"]],
        city="Chennai",
    )
    donors.append(priya)

    vikram = _make_donor(
        "Vikram", "Desai", "Year-End Appeal Email", 600, "Lapsed",
        [interest_by_name["Habitat Protection"]],
        city="Pune",
    )
    donors.append(vikram)

    ishita = _make_donor(
        "Ishita", "Rao", "Referral", 90, "Prospect",
        [interest_by_name["Human-Wildlife Conflict"], interest_by_name["Education"]],
        city="Hyderabad",
    )
    donors.append(ishita)

    # --- Remaining donors, generated in bulk for a realistic directory ---
    used_names = {(d.first_name, d.last_name) for d in donors}
    while len(donors) < 30:
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        if (first, last) in used_names:
            continue
        used_names.add((first, last))
        n_interests = random.randint(1, 3)
        chosen = random.sample(interests, n_interests)
        donor = _make_donor(
            first, last, random.choice(ACQUISITION_SOURCES),
            random.randint(10, 700), random.choice(RELATIONSHIP_STATUSES),
            chosen,
        )
        donors.append(donor)

    return donors, {"ananya": ananya, "rohan": rohan, "priya": priya, "vikram": vikram, "ishita": ishita}


def seed_donations(donors, campaigns, hero):
    donations = []

    def add(donor, amount, days_ago, campaign, purpose, status="Completed"):
        d = Donation(
            individual_donor_id=donor.id, amount=amount, currency="INR",
            donation_date=_d(-days_ago), payment_source=random.choice(PAYMENT_SOURCES),
            campaign_id=campaign.id if campaign else None, purpose=purpose, status=status,
            reference=f"RZP{random.randint(100000,999999)}",
        )
        db.session.add(d)
        donations.append(d)
        return d

    elephant_campaign = next(c for c in campaigns if "Elephant" in c.name)
    tiger_campaign = next(c for c in campaigns if "Tiger Guardians" in c.name)
    rescue_campaign = next(c for c in campaigns if "Rescue" in c.name)
    year_end_campaign = next(c for c in campaigns if "Year-End" in c.name)

    add(hero["ananya"], 2000, 200, elephant_campaign, "Elephant corridor protection")
    add(hero["ananya"], 5000, 45, elephant_campaign, "Elephant Conservation 2026 appeal")

    add(hero["rohan"], 25000, 380, tiger_campaign, "Tiger ranger support")
    add(hero["rohan"], 50000, 180, tiger_campaign, "Tiger habitat protection")
    add(hero["rohan"], 15000, 20, None, "General fund")

    add(hero["priya"], 3000, 130, rescue_campaign, "Wildlife rescue equipment")
    add(hero["priya"], 3500, 60, None, "General fund")

    add(hero["vikram"], 10000, 590, year_end_campaign, "Year-end appeal 2024")

    add(hero["ishita"], 1000, 80, None, "First-time gift")

    remaining_donors = [d for d in donors if d not in hero.values()]
    while len(donations) < 40:
        donor = random.choice(remaining_donors)
        amount = random.choice([500, 1000, 1500, 2000, 2500, 5000, 7500, 10000])
        campaign = random.choice(campaigns + [None, None])
        add(donor, amount, random.randint(5, 500), campaign,
            random.choice(["General fund", "Elephant corridor", "Tiger reserve support",
                            "Rescue equipment", "Education kits"]),
            status=random.choice(["Completed", "Completed", "Completed", "Pending"]))

    db.session.flush()
    return donations


def seed_org_donations_and_more(orgs):
    """A handful of organisation-linked donations, beyond grants."""
    for org in orgs[:4]:
        d = Donation(
            organisation_id=org.id, amount=random.choice([50000, 75000, 100000]),
            currency="INR", donation_date=_d(-random.randint(30, 200)),
            payment_source="Bank Transfer", purpose="Corporate contribution", status="Completed",
            reference=f"RZP{random.randint(100000,999999)}",
        )
        db.session.add(d)
    db.session.flush()


def seed_campaign_engagements(donors, campaigns, hero):
    engagements = []

    def add(donor, campaign, days_ago, etype, sent=True, opened=True, clicked=False):
        e = CampaignEngagement(
            individual_donor_id=donor.id, campaign_id=campaign.id,
            email_sent=sent, email_opened=opened, email_clicked=clicked,
            engagement_date=_d(-days_ago), engagement_type=etype,
        )
        db.session.add(e)
        engagements.append(e)

    elephant_campaign = next(c for c in campaigns if "Elephant" in c.name)
    add(hero["ananya"], elephant_campaign, 10, "Email Open", opened=True)
    add(hero["ananya"], elephant_campaign, 44, "Email Click", opened=True, clicked=True)

    tiger_campaign = next(c for c in campaigns if "Tiger Guardians" in c.name)
    add(hero["rohan"], tiger_campaign, 25, "Email Click", opened=True, clicked=True)

    for donor in donors:
        if random.random() < 0.5:
            campaign = random.choice(campaigns)
            opened = random.random() < 0.6
            clicked = opened and random.random() < 0.4
            add(donor, campaign, random.randint(2, 120),
                "Email Click" if clicked else ("Email Open" if opened else "Email Sent"),
                sent=True, opened=opened, clicked=clicked)

    db.session.flush()
    return engagements


def seed_event_attendance(donors, orgs, events, hero):
    talk = next(e for e in events if e.name == "Wildlife Awareness Talk")
    field_visit = next(e for e in events if "Bandipur" in e.name)
    gala = next(e for e in events if "Gala" in e.name)
    webinar = next(e for e in events if "Webinar" in e.name)
    csr_meet = next(e for e in events if "CSR Partners" in e.name)

    def add(event, donor=None, org=None, status="Attended", days_ago=None):
        a = EventAttendance(
            event_id=event.id,
            individual_donor_id=donor.id if donor else None,
            organisation_id=org.id if org else None,
            attendance_status=status,
            registered_at=_d(-(days_ago or random.randint(5, 200))),
        )
        db.session.add(a)

    add(talk, donor=hero["ananya"], status="Attended", days_ago=76)
    add(field_visit, donor=hero["rohan"], status="Attended", days_ago=52)
    add(gala, donor=hero["rohan"], status="Attended", days_ago=201)
    add(webinar, donor=hero["priya"], status="Attended", days_ago=21)
    add(csr_meet, org=orgs[0], status="Attended", days_ago=11)
    add(csr_meet, org=orgs[2], status="Registered", days_ago=9)

    for donor in donors:
        if random.random() < 0.4:
            event = random.choice(events)
            add(event, donor=donor, status=random.choice(["Attended", "Registered", "No-show"]))

    db.session.flush()


def seed_communications(donors, orgs, hero):
    comms = []

    def add(donor=None, org=None, ctype="Email", subject="", summary="", days_ago=10,
             direction="Outbound", status="Sent"):
        c = Communication(
            individual_donor_id=donor.id if donor else None,
            organisation_id=org.id if org else None,
            communication_type=ctype, subject=subject, content_summary=summary,
            communication_date=_d(-days_ago), direction=direction, status=status,
        )
        db.session.add(c)
        comms.append(c)

    add(donor=hero["ananya"], ctype="Email", subject="Thank you for your gift",
        summary="Thank-you note after Rs. 2,000 donation", days_ago=198, status="Opened")
    add(donor=hero["ananya"], ctype="Email", subject="Elephant Conservation 2026",
        summary="Campaign appeal email", days_ago=44, status="Clicked")

    add(donor=hero["rohan"], ctype="Email", subject="Impact Report: Tiger Rangers",
        summary="Annual impact report shared with major donor", days_ago=170, status="Opened")
    add(org=next(o for o in orgs if o.name == "ABC Foundation"), ctype="Email",
        subject="Grant Reporting Reminder", summary="Reminder about upcoming reporting deadline",
        days_ago=5, direction="Outbound", status="Sent")
    add(org=orgs[1], ctype="Email", subject="Annual Conservation Report",
        summary="Annual report shared with institutional partner", days_ago=150, status="Opened")
    add(org=orgs[2], ctype="Email", subject="Wildlife Rescue Impact Update",
        summary="Programme impact update shared with CSR partner", days_ago=80, status="Clicked")
    add(org=orgs[3], ctype="Email", subject="Year-End Appeal: Protecting Forest Habitats",
        summary="Year-end campaign email shared with research institution", days_ago=40, status="Opened")

    all_people = [(d, None) for d in donors] + [(None, o) for o in orgs]
    subjects = [
        ("Newsletter: Monsoon Update", "Quarterly newsletter sent"),
        ("Thank You for Attending", "Post-event thank you note"),
        ("Impact Update", "Sharing recent conservation impact"),
        ("Year-End Appeal", "Year-end giving appeal email"),
        ("Follow-up on Donation", "Follow-up after recent gift"),
    ]
    while len(comms) < 60:
        donor, org = random.choice(all_people)
        subj, summ = random.choice(subjects)
        add(donor=donor, org=org, ctype=random.choice(["Email", "Newsletter", "WhatsApp", "SMS"]),
            subject=subj, summary=summ, days_ago=random.randint(3, 400),
            direction=random.choice(["Outbound", "Outbound", "Inbound"]),
            status=random.choice(["Sent", "Opened", "Clicked", "Received"]))

    db.session.flush()
    return comms


def seed_interactions(donors, orgs, hero):
    interactions = []

    def add(donor=None, org=None, itype="Call", days_ago=10, summary="", notes="",
             next_step="", follow_up_days=None):
        i = Interaction(
            individual_donor_id=donor.id if donor else None,
            organisation_id=org.id if org else None,
            interaction_type=itype, interaction_date=_d(-days_ago),
            summary=summary, notes=notes, next_step=next_step,
            follow_up_date=_d(follow_up_days) if follow_up_days is not None else None,
        )
        db.session.add(i)
        interactions.append(i)
        return i

    add(donor=hero["ananya"], itype="Event", days_ago=76,
        summary="Attended Wildlife Awareness Talk",
        notes="Engaged and asked questions about elephant corridors near Bengaluru.",
        next_step="Add to elephant conservation interest list")

    add(donor=hero["rohan"], itype="Meeting", days_ago=52,
        summary="Field visit to Bandipur Tiger Reserve",
        notes="Very engaged, discussed potential for a larger multi-year commitment.",
        next_step="Prepare major-gift proposal", follow_up_days=-25)

    add(org=next(o for o in orgs if o.name == "ABC Foundation"), itype="Call", days_ago=30,
        summary="Quarterly grant check-in call with Rahul Mehta",
        notes="Discussed ranger deployment progress. Reporting deadline flagged as upcoming.",
        next_step="Prepare and send annual impact report", follow_up_days=10)

    add(donor=hero["priya"], itype="Email", days_ago=58,
        summary="Sent thank-you note after webinar attendance",
        notes="Priya asked about volunteering opportunities in rescue operations.",
        next_step="Share volunteer programme details", follow_up_days=-40)

    add(donor=hero["vikram"], itype="Call", days_ago=400,
        summary="Initial acquisition call after year-end gift",
        notes="Vikram has not engaged since this call. Consider re-engagement.",
        next_step="Reconnect regarding habitat protection updates")

    all_people = [(d, None) for d in donors] + [(None, o) for o in orgs]
    summaries = [
        ("Call", "Check-in call about ongoing engagement"),
        ("WhatsApp", "Quick WhatsApp update on programme progress"),
        ("Meeting", "In-person meeting to discuss giving plans"),
        ("Email", "Email exchange about conservation interests"),
        ("Other", "General relationship touchpoint"),
    ]
    while len(interactions) < 40:
        donor, org = random.choice(all_people)
        itype, summ = random.choice(summaries)
        follow = random.choice([None, None, random.randint(-10, 25)])
        add(donor=donor, org=org, itype=itype, days_ago=random.randint(5, 500),
            summary=summ, notes="", next_step=random.choice(["", "Follow up next quarter", "Send update"]),
            follow_up_days=follow)

    db.session.flush()
    return interactions


def seed_suggested_actions(donors, orgs, hero):
    actions = []

    def add(donor=None, org=None, action_type="", reason="", suggested_offset=0,
            due_offset=7, priority="Medium", status="Pending"):
        a = SuggestedAction(
            individual_donor_id=donor.id if donor else None,
            organisation_id=org.id if org else None,
            action_type=action_type, reason=reason,
            suggested_date=_d(-suggested_offset), due_date=_d(due_offset),
            priority=priority, status=status,
        )
        db.session.add(a)
        actions.append(a)

    add(donor=hero["ananya"], action_type="Send personalised elephant conservation impact update",
        reason="Donor has repeatedly engaged with elephant conservation content and made a recent "
               "donation. No personal communication has been recorded since the last interaction.",
        suggested_offset=1, due_offset=6, priority="High")

    abc = next(o for o in orgs if o.name == "ABC Foundation")
    add(org=abc, action_type="Prepare annual impact report",
        reason="Annual reporting deadline for the Tiger Conservation Grant is approaching.",
        suggested_offset=2, due_offset=12, priority="High")

    add(donor=hero["rohan"], action_type="Prepare major-gift proposal",
        reason="Donor showed strong interest during a recent field visit and has a history of "
               "large gifts toward tiger conservation.",
        suggested_offset=5, due_offset=15, priority="High")

    add(donor=hero["vikram"], action_type="Review for re-engagement",
        reason="Donor has not been contacted or engaged with campaigns in over a year despite "
               "an initial strong gift.",
        suggested_offset=3, due_offset=20, priority="Medium")

    add(donor=hero["priya"], action_type="Share volunteer programme details",
        reason="Donor expressed interest in volunteering for wildlife rescue during a recent "
               "communication and this has not yet been followed up on.",
        suggested_offset=1, due_offset=5, priority="Medium")

    remaining_donors = [d for d in donors if d not in hero.values()]
    remaining_orgs = list(orgs)
    action_types = [
        ("Review for re-engagement", "No recent activity recorded for this contact."),
        ("Send thank-you note", "Recent donation has not yet been acknowledged."),
        ("Share upcoming event invite", "Donor's interests align with an upcoming event."),
        ("No immediate action required", "No strong signal for outreach at this time."),
    ]
    while len(actions) < 20:
        if random.random() < 0.7 and remaining_donors:
            donor, org = random.choice(remaining_donors), None
        else:
            donor, org = None, random.choice(remaining_orgs)
        atype, reason = random.choice(action_types)
        status = random.choice(["Pending", "Pending", "Reviewed", "Completed", "Dismissed"])
        add(donor=donor, org=org, action_type=atype, reason=reason,
            suggested_offset=random.randint(0, 20), due_offset=random.randint(-5, 30),
            priority=random.choice(["Low", "Medium", "High"]), status=status)

    db.session.flush()
    return actions


def run_seed_if_needed():
    """Populate the database with dummy sample data if it is currently empty."""
    if IndividualDonor.query.count() > 0:
        _refresh_organisation_relationship_data()
        return

    interests = seed_interests()
    campaigns = seed_campaigns()
    events = seed_events()
    orgs = seed_organisations(interests)
    seed_grants(orgs)
    donors, hero = seed_donors(interests)
    seed_donations(donors, campaigns, hero)
    seed_org_donations_and_more(orgs)
    seed_campaign_engagements(donors, campaigns, hero)
    seed_event_attendance(donors, orgs, events, hero)
    seed_communications(donors, orgs, hero)
    seed_interactions(donors, orgs, hero)
    seed_suggested_actions(donors, orgs, hero)

    db.session.commit()
    print("CWS prototype database seeded with sample data.")


def _refresh_organisation_relationship_data():
    """Keep the current prototype database aligned with the organisation seed records."""
    profiles = {
        "ABC Foundation": ("Referral from a conservation partner", -520, ["Tiger Conservation", "Habitat Protection"]),
        "Nilgiri Corporate Trust": ("Grant application", -540, ["Elephant Conservation", "Habitat Protection"]),
        "Greenleaf CSR Initiatives": ("CSR outreach meeting", -530, ["Education", "Wildlife Rescue"]),
        "Bengaluru Institute of Sciences": ("Research partnership referral", -560, ["Tiger Conservation", "Education"]),
        "Wildstream Corporate Pvt Ltd": ("Corporate volunteering introduction", -550, ["Habitat Protection", "Human-Wildlife Conflict"]),
        "Sahyadri Trust": ("Referral from a conservation partner", -525, ["Wildlife Rescue", "Habitat Protection"]),
        "Horizon Foundation": ("Grant application", -570, ["Education", "Human-Wildlife Conflict"]),
        "EverGreen CSR Council": ("CSR outreach meeting", -515, ["Elephant Conservation", "Education"]),
    }
    interest_by_name = {interest.name: interest for interest in Interest.query.all()}
    for org in Organisation.query.all():
        if org.relationship_status == "Major Donor":
            org.relationship_status = "Active"
        profile = profiles.get(org.name)
        if profile:
            source, acquisition_offset, interest_names = profile
            org.acquisition_source = source
            org.acquisition_date = _d(acquisition_offset)
            org.interests = [interest_by_name[name] for name in interest_names if name in interest_by_name]
    campaign_messages = [
        ("Nilgiri Corporate Trust", "Annual Conservation Report", "Annual report", -150, "Opened"),
        ("Greenleaf CSR Initiatives", "Wildlife Rescue Impact Update", "Programme impact update", -80, "Clicked"),
        ("Bengaluru Institute of Sciences", "Year-End Appeal: Protecting Forest Habitats", "Year-end campaign email", -40, "Opened"),
    ]
    for org_name, subject, summary, offset, status in campaign_messages:
        org = Organisation.query.filter_by(name=org_name).first()
        if org and not Communication.query.filter_by(organisation_id=org.id, subject=subject).first():
            db.session.add(Communication(
                organisation_id=org.id, communication_type="Email", subject=subject,
                content_summary=summary, communication_date=_d(offset),
                direction="Outbound", status=status,
            ))
    db.session.commit()
