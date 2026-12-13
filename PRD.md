# PRD.md
# HealthBridge AI: Product Requirements Document

**Version:** 1.0  
**Project type:** 24-hour hackathon MVP  
**Initial geography:** Mysuru district, Karnataka, India  
**Tagline:** Better living. Better health.

## 1. Product overview

HealthBridge AI is a consent-based platform that helps people identify basic needs, discover potentially suitable government welfare schemes and connect with approved local support services.

The MVP focuses on food and medicine assistance within Mysuru district. It combines scheme information, rules-based eligibility guidance, local provider matching and referral outcome tracking.

HealthBridge AI is an information and referral platform. It is not a government authority, benefits administrator, medical provider or guarantee of assistance.

## 2. Problem

People may need food or medicine assistance but may not know:
- Which government schemes or support services exist.
- Whether they may meet a scheme's published eligibility criteria.
- Which documents are required.
- Where and how to apply.
- Which local organizations may provide relevant help.

Information may be spread across different departments and organizations. Referrals can also lack clear follow-up, leaving the person and referring worker unsure whether assistance was received.

## 3. Vision and value proposition

**Vision:** Make it easier for people to move from identifying a basic need to finding relevant, understandable and actionable support.

**Value proposition:**
- One place to explore relevant schemes and local services.
- Plain-language explanations in Kannada and English.
- Recommendations based on documented criteria and location.
- Consent-based referrals.
- Clear status tracking where a provider participates in the platform.

## 4. Target users

### 4.1 Citizens
People seeking information about food or medicine assistance.

### 4.2 Patients and families
People who need help accessing or affording medicines or food.

### 4.3 Health workers and community volunteers
Authorized workers who help people complete screening and follow up on referrals.

### 4.4 Service providers
Approved NGOs, food support centres, medicine assistance organizations and other local organizations.

### 4.5 Administrators
Authorized staff who maintain scheme information, provider records and platform operations.

## 5. MVP scope

### Included
- One district: Mysuru (initial demo localities: Saraswathipuram, Vijayanagar, Kuvempunagar, Jayanagar, Nazarbad, Gokulam, Hebbal, Chamundipuram, and `Other (Mysuru District)`).
- Food assistance and medicine assistance (structured as extensible category definitions so future categories such as education, housing, and pensions can be added later without major restructuring).
- Public read-only browsing of schemes and providers without login; Supabase authentication required for needs assessments, consent, referrals, and protected role dashboards (or an approved health-worker assisted workflow).
- Needs questionnaire.
- Kannada and English interface.
- Admin-curated government scheme information.
- Rules-based indication of potentially matching published eligibility criteria.
- Local provider directory and location display.
- Provider suitability ranking using category match, location and availability.
- Consent before sharing a referral.
- Provider accept/decline workflow.
- Referral status tracking.
- Dual confirmation of delivery by provider and citizen or authorized health worker.
- Admin management of schemes and providers.
- Demo data clearly labelled as demo.

### Not included in the initial MVP
- Nationwide coverage.
- All welfare categories.
- Automatic government application submission.
- Government account login or access to private government records.
- Guarantee of scheme eligibility, application approval or benefit payment.
- Medical diagnosis or treatment advice.
- Financial transactions.
- Unverified claims that a provider is operating or has capacity.
- Complex enterprise integrations.

Education, employment, pensions, housing and other categories may be future extensions, not MVP commitments.

## 6. Core user journeys

### Journey A: Discover a government scheme
1. Citizen opens the application and selects Kannada or English.
2. Citizen selects food or medicine assistance.
3. Citizen answers only the questions needed for relevant scheme criteria.
4. Backend rules compare the answers with the currently documented criteria.
5. The application displays potentially matching schemes.
6. Each result shows eligibility conditions, benefits as published, required documents, official source, application instructions and last-verified date.
7. Citizen opens the official application or information page.

The platform must say “potentially matches the published criteria” rather than “you are eligible” unless an authorized scheme authority has made that decision.

### Journey B: Find local support
1. Citizen completes the needs questionnaire and provides a locality or location with permission.
2. Backend searches approved providers matching the need category.
3. Results are ranked by suitability, distance and availability.
4. Citizen views provider details and chooses whether to request a referral.
5. The platform explains what information will be shared.
6. Citizen explicitly consents.
7. A referral is created and assigned to the selected provider.

### Journey C: Provider processes a referral
1. Provider signs in.
2. Provider views only referrals assigned to that provider.
3. Provider accepts or declines.
4. If declined, the citizen can be shown another suitable provider.
5. If accepted and assistance is delivered, provider records delivery.
6. Citizen or authorized health worker confirms delivery.
7. Referral closes only when both required confirmations are recorded.

### Journey D: Assisted screening
1. Authorized health worker signs in.
2. Worker helps a citizen complete the questionnaire.
3. The system records who entered the information and on whose behalf.
4. Citizen consent is obtained before any referral information is shared.
5. Worker can view only records permitted by their role and assignment.

## 7. Functional requirements

### FR-01: Authentication and access
- Support secure sign-in for applicable roles.
- Support roles: citizen, health worker, provider and admin.
- Enforce authorization on the backend, not only in the user interface.
- Do not assume a user is an admin based on client-supplied role data.

### FR-02: Language
- Provide Kannada and English UI labels and core content.
- Store a user's preferred language.
- Do not machine-translate official legal eligibility text without retaining the authoritative source text.
- Clearly identify content that has not been translated or reviewed.

### FR-03: Needs assessment
- Support food and medicine categories.
- Ask only questions required for matching or safe referral.
- Validate inputs.
- Allow the user to review answers before submitting.
- Avoid collecting diagnosis or unrelated sensitive information.

### FR-04: Scheme catalogue
Each scheme record should include:
- Scheme name and administering department.
- Assistance category.
- Description.
- Published eligibility criteria.
- Benefits, where confirmed by the official source.
- Required documents, where confirmed.
- Application instructions.
- Official URL.
- Source reference.
- Last verification date.
- Publication/active status.
- Data confidence or verification status.

### FR-05: Scheme matching
- Use explicit, reviewable backend rules based on published criteria.
- Show which criteria appear to match and which are unknown or unmet.
- If required information is missing, ask for it or show “not enough information”.
- Do not infer missing facts.
- Do not use an LLM as the eligibility decision-maker.

### FR-06: Local provider catalogue
Each provider should have:
- Organization name and description.
- Assistance categories.
- Address and district/locality.
- Coordinates when available and verified.
- Contact method.
- Availability status and last-updated time.
- Verification status and evidence/source.
- Whether the record is real, demo or simulated.

Only approved records should be presented as verified.

### FR-07: Provider matching
- Match the need category.
- Exclude inactive or unapproved providers from verified results.
- Consider location and availability.
- Explain that distance and availability may be approximate or stale.
- Do not imply a provider has capacity unless it has recently confirmed it.

### FR-08: Consent
- Explain the referral purpose and exact information to be shared.
- Obtain explicit consent before creating or sending a referral.
- Store consent timestamp, purpose, user and referral association.
- Support withdrawal for future sharing.
- Explain that withdrawal cannot undo information already received by a provider.

### FR-09: Referral workflow
Statuses:
- `SENT`
- `ACCEPTED`
- `DECLINED`
- `DELIVERED_PENDING_CONFIRMATION`
- `COMPLETED`
- `CANCELLED`

Rules:
- Create a referral only after consent.
- Only the assigned provider can accept or decline.
- A declined referral may lead to another recommendation.
- Provider delivery confirmation alone does not close a referral.
- Citizen or authorized health-worker confirmation is also required.
- Record status history and timestamps.
- Prevent duplicate submissions caused by retries.

### FR-10: Dashboards
Citizen:
- Needs and recommendations.
- Scheme details.
- Provider results.
- Own referrals and statuses.
- Consent controls.

Provider:
- Assigned incoming referrals.
- Minimum necessary referral details.
- Accept/decline.
- Delivery confirmation.

Health worker:
- Assisted screening.
- Authorized assigned cases.
- Follow-up and confirmation where permitted.

Admin:
- Scheme management.
- Provider management and verification.
- Referral oversight.
- Audit history.

## 8. Screens

1. Landing/welcome.
2. Language selection.
3. Login/register.
4. Citizen dashboard.
5. Need category selection.
6. Screening questionnaire.
7. Review answers.
8. Scheme recommendation list.
9. Scheme details.
10. Local provider list.
11. Provider map.
12. Provider details.
13. Referral consent.
14. Referral status and history.
15. Citizen profile/settings.
16. Provider dashboard.
17. Provider referral detail.
18. Health-worker dashboard and assisted screening.
19. Admin dashboard.
20. Scheme management.
21. Provider management.
22. Referral monitoring.

The team may combine screens where that keeps the 24-hour MVP manageable.

## 9. Roles and permissions

| Role | Allowed access |
|---|---|
| Citizen | Own profile, own screening, scheme/provider information, own consent and referrals |
| Health worker | Assigned/authorized assisted cases and permitted follow-up actions |
| Provider | Referrals assigned to that provider; minimum necessary details |
| Admin | Scheme/provider management and operational oversight |

Admin privileges must be assigned through trusted server-side configuration or controlled administrative provisioning.

## 10. Data requirements

Core collections:
- `users`
- `needs`
- `schemes`
- `providers`
- `consents`
- `referrals`
- `referral_events`
- `confirmations`
- `audit_logs` (if implemented in the MVP)

Detailed fields, ownership and rules are defined in `DATABASE.md`.

## 11. AI responsibilities

### Rules engine
- Evaluates published scheme criteria.
- Determines whether criteria appear to match, do not match or are unknown.
- Applies transparent priority rules if priority is required.

### Recommendation engine
- Ranks relevant schemes and providers.
- Uses category fit, location, availability and verification state.
- Does not override scheme criteria or provider verification.

### LLM assistant
- Explains approved scheme/provider information in plain language.
- Helps classify a user's stated need into the supported categories.
- Answers questions using retrieved, approved content.
- Must identify uncertainty and link to authoritative sources.
- Must not invent schemes, eligibility, benefits, deadlines, documents or official links.
- Must not make medical diagnoses or treatment recommendations.

## 12. Integrations

- Supabase Authentication.
- Supabase PostgreSQL (with Row Level Security).
- OpenStreetMap map tiles through Leaflet, subject to provider usage policies.
- LLM API only if configured and tested.
- Speech-to-Text only if configured and tested.

Government portals are linked as external destinations in the MVP. No government integration is assumed.

## 13. Non-functional requirements

### Security and privacy
- Server-side authorization for every protected operation.
- Minimum necessary personal data.
- Consent before referral sharing.
- No secrets in frontend bundles or source control.
- Avoid logging personal, health or financial details.
- Validate all input on the backend.
- Use HTTPS in deployment.

### Reliability
- Handle database and external API failures gracefully.
- Prevent duplicate referral creation.
- Preserve referral event history.
- Distinguish unknown status from failure.

### Usability
- Mobile-first responsive interface.
- Clear language and simple instructions.
- Accessible forms and keyboard navigation.
- Kannada and English for core journeys.

### Performance
- Paginate lists where necessary.
- Avoid loading all users, schemes or referrals at once.
- Keep map markers limited to relevant results.

### Maintainability
- Reusable React components.
- Modular Flask routes/services.
- Centralized validation and error handling.
- Documented environment variables.

## 14. Loading, empty and error states

Loading:
- Screening submission.
- Scheme matching.
- Provider search.
- Map loading.
- Referral submission and status update.

Empty:
- No scheme match.
- Insufficient answers to evaluate criteria.
- No approved provider for the category/location.
- No referrals.
- No incoming provider referrals.

Error:
- Sign-in failure.
- Network or database unavailable.
- AI provider unavailable.
- Invalid questionnaire input.
- Consent not recorded.
- Referral action not authorized.
- Referral submission failed.

Always explain what happened and offer a safe next action. Do not show fabricated success states.

## 15. Success criteria

The MVP is successful when:
1. A citizen can access the application.
2. A citizen can complete food or medicine screening.
3. The system evaluates documented scheme criteria using deterministic rules.
4. Results show authoritative source details and verification date.
5. Approved local providers can be searched and displayed.
6. A referral cannot be created without consent.
7. The assigned provider can accept or decline.
8. A decline can lead to an alternative provider recommendation.
9. Delivery requires provider and citizen/authorized-worker confirmation.
10. Users cannot access other users' private records.
11. Admins can manage scheme and provider records.
12. Core flows work on mobile and desktop.
13. Tests cover critical permissions and referral transitions.

## 16. Assumptions and decisions requiring approval

### Approved Phase 0 MVP decisions
- **Mysuru district coverage**: Initial operational localities for the hackathon demo are `Saraswathipuram`, `Vijayanagar`, `Kuvempunagar`, `Jayanagar`, `Nazarbad`, `Gokulam`, `Hebbal`, `Chamundipuram`, and `Other (Mysuru District)`.
- **Categories & extensibility**: `food` and `medicine` are the only MVP categories, covering both general food/welfare support and healthcare/medicine assistance. Category configuration, screening schemas, and scheme rules are structured modularly so future categories (education, housing, pensions, etc.) can be added without architectural restructuring.
- **Public vs. authenticated access**: Public users may browse schemes and local providers without logging in. Authentication (Supabase Auth Email/Password) is required to submit or save needs assessments, run personalized scheme matching on saved needs, record consent, create/track referrals, or access role dashboards.
- **Verified vs. demo/unverified records**: Schemes are curated from official sources; any scheme not yet verified against a live official portal must be flagged (`isDemo: true` and/or `verificationStatus: "needs_review"`) and never displayed as officially verified. Demo provider records are visibly labelled as demo/simulated and never marked as verified real organizations.
- **Minimum screening questions**: Common non-sensitive fields (`locality`, `ageGroup` bracket, `rationCardType` status without card number, `hasStateHealthCard` yes/no/unsure, `urgency`), plus food-specific (`foodSupportType`, `householdSize`) or medicine-specific (`medicineSupportType`, `hasDoctorPrescription` yes/no/unsure) fields. No diagnoses, prescriptions, government ID numbers, or exact street addresses are collected.
- **Role provisioning**: Public self-registration creates `citizen` accounts only. Demo `admin`, `provider`, and `health_worker` accounts are provisioned via a controlled offline seed script.
- **AI explanation & voice**: `POST /api/v1/assistant/explain` uses a deterministic template fallback first and optionally calls a server-side LLM API when configured; Speech-to-Text is deferred unless core MVP and QA finish early.

### Open items for post-hackathon / ongoing review
- Kannada translations require native/team review before production release.
- Official portal URLs and eligibility rules for every curated scheme must be verified before marking `verificationStatus: "verified"`.

## 17. Future enhancements

- Education and scholarships.
- Employment and skills support.
- Housing and pension assistance.
- Disability-related support.
- More districts and languages.
- Approved government API integrations.
- Provider capacity integrations.
- Application progress integrations where official APIs permit.

## 18. Product goal

Help a person move from:

“I need help, but I do not know where to find it.”

To:

“I can understand the support I may qualify for, find a relevant service, learn how to apply and track a referral where the service supports tracking.”
