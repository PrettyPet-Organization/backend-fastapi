import enum


class AccountType(str, enum.Enum):
    individual = "individual"
    legal = "legal"


class PlatformRoleName(str, enum.Enum):
    moderator = "moderator"
    developer = "developer"
    user = "user"
    creator = "creator"
    legal = "legal"


class Gender(str, enum.Enum):
    male = "male"
    female = "female"
    other = "other"


class SkillLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class ProjectType(str, enum.Enum):
    basic = "basic"
    custom = "custom"


class DevFormat(str, enum.Enum):
    with_ai = "with_ai"
    without_ai = "without_ai"


class ProjectStatus(str, enum.Enum):
    draft = "draft"
    recruiting = "recruiting"
    active = "active"
    finished = "finished"
    expired = "expired"


class ApplicationStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"


class MessageType(str, enum.Enum):
    text = "text"
    system = "system"


class StarTxnReason(str, enum.Enum):
    signup_bonus = "signup_bonus"
    create_project = "create_project"
    join_project = "join_project"
    purchase = "purchase"
    refund = "refund"
    admin_adjust = "admin_adjust"


class NotificationType(str, enum.Enum):
    application_received = "application_received"
    application_accepted = "application_accepted"
    application_rejected = "application_rejected"
    new_message = "new_message"
    project_expiring = "project_expiring"
    project_expired = "project_expired"
    project_finished = "project_finished"
    award_earned = "award_earned"
    system = "system"
