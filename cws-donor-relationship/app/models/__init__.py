# Import every model so that db.create_all() and relationship string
# lookups ("Donation", "Interaction", ...) can resolve correctly
# regardless of which module is imported first.

from app.models.donor import IndividualDonor, Interest, donor_interest
from app.models.organisation import Organisation, OrganisationContact, ORGANISATION_TYPES
from app.models.donation import Donation
from app.models.interaction import Interaction, Communication, INTERACTION_TYPES
from app.models.campaign import Campaign, CampaignEngagement
from app.models.event import Event, EventAttendance
from app.models.grant import Grant
from app.models.suggested_action import SuggestedAction

__all__ = [
    "IndividualDonor", "Interest", "donor_interest",
    "Organisation", "OrganisationContact", "ORGANISATION_TYPES",
    "Donation",
    "Interaction", "Communication", "INTERACTION_TYPES",
    "Campaign", "CampaignEngagement",
    "Event", "EventAttendance",
    "Grant",
    "SuggestedAction",
]
