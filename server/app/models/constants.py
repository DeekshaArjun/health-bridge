"""Shared domain constants, enums, and PostgreSQL table names."""

TABLES = {
    "users": "users",
    "needs": "needs",
    "schemes": "schemes",
    "providers": "providers",
    "consents": "consents",
    "referrals": "referrals",
    "referral_events": "referral_events",
    "confirmations": "confirmations",
    "audit_logs": "audit_logs",
    "benefit_feedback": "benefit_feedback",
}

ROLES = ("citizen", "health_worker", "provider", "admin")
USER_STATUSES = ("active", "disabled")
LANGUAGES = ("en", "kn")

SCHEME_VERIFICATION_STATUSES = ("verified", "needs_review", "inactive")
SCHEME_COVERAGES = ("district", "state", "national")

PROVIDER_VERIFICATION_STATUSES = ("verified", "pending", "rejected")
PROVIDER_AVAILABILITY_STATUSES = ("available", "unavailable", "unknown")
PROVIDER_SERVICE_TYPES = ("food_center", "medicine_service", "community_org")
SCHEME_TYPES = ("government_welfare", "community_support")

CONSENT_STATUSES = ("granted", "withdrawn")

REFERRAL_STATUSES = (
    "SENT",
    "ACCEPTED",
    "DECLINED",
    "DELIVERED_PENDING_CONFIRMATION",
    "COMPLETED",
    "CANCELLED",
)

REFERRAL_TRANSITIONS = {
    "SENT": ("ACCEPTED", "DECLINED", "CANCELLED"),
    "ACCEPTED": ("DELIVERED_PENDING_CONFIRMATION", "CANCELLED"),
    "DECLINED": (),
    "DELIVERED_PENDING_CONFIRMATION": ("COMPLETED",),
    "COMPLETED": (),
    "CANCELLED": (),
}

CONFIRMATION_TYPES = ("provider_delivery", "recipient_received")

FEEDBACK_TARGET_TYPES = ("scheme", "provider")
FEEDBACK_OUTCOME_STATUSES = ("received", "applied_pending", "facing_issue")

# Approved Phase 0 non-sensitive screening answer enums
SCREENING_AGE_GROUPS = ("under_18", "18_to_59", "60_plus")
SCREENING_RATION_TYPES = ("bpl_or_antyodaya", "apl", "none", "unsure")
SCREENING_YES_NO_UNSURE = ("yes", "no", "unsure")
SCREENING_URGENCY = ("immediate", "this_week", "ongoing")
FOOD_SUPPORT_TYPES = ("cooked_meals", "dry_rations", "both")
HOUSEHOLD_SIZES = ("1", "2_to_4", "5_plus")
MEDICINE_SUPPORT_TYPES = ("cost_assistance", "generic_medicine_access", "clinic_navigation")
