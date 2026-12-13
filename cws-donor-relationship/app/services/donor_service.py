"""
Shared query/filter helpers for individual donors and organisations,
used by the directory list views.
"""
from app.models import IndividualDonor, Organisation, Interest


def filter_donors(query_params):
    q = IndividualDonor.query

    search = (query_params.get("q") or "").strip()
    if search:
        like = f"%{search}%"
        q = q.filter(
            (IndividualDonor.first_name.ilike(like)) |
            (IndividualDonor.last_name.ilike(like)) |
            (IndividualDonor.email.ilike(like))
        )

    status = query_params.get("status")
    if status:
        q = q.filter(IndividualDonor.relationship_status == status)

    source = query_params.get("source")
    if source:
        q = q.filter(IndividualDonor.acquisition_source == source)

    interest_id = query_params.get("interest")
    if interest_id:
        q = q.filter(IndividualDonor.interests.any(Interest.id == int(interest_id)))

    return q.order_by(IndividualDonor.first_name.asc()).all()


def filter_organisations(query_params):
    q = Organisation.query

    search = (query_params.get("q") or "").strip()
    if search:
        like = f"%{search}%"
        q = q.filter(Organisation.name.ilike(like))

    otype = query_params.get("type")
    if otype:
        q = q.filter(Organisation.organisation_type == otype)

    status = query_params.get("status")
    if status:
        q = q.filter(Organisation.relationship_status == status)

    return q.order_by(Organisation.name.asc()).all()
