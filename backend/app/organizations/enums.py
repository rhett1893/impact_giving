from enum import StrEnum

class OrganizationStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"

class OrganizationType(StrEnum):
    NONPROFIT = "nonprofit"
    FOUNDATION = "foundation"
    COMMUNITY_ORGANIZATION = "community_organization"
    RELIGIOUS_ORGANIZATION = "religious_organization"
    GOVERNMENT_PROGRAM = "government_program"
    OTHER = "other"



