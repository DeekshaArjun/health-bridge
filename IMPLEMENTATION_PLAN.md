# IMPLEMENTATION_PLAN.md
# HealthBridge AI: 24-Hour MVP Implementation Plan

## 1. Delivery strategy

Build a narrow, demonstrable end-to-end flow before polishing optional features.

**Critical demo flow:**
Citizen signs in → selects food or medicine need → receives scheme guidance and provider matches → gives consent → provider accepts → provider marks delivered → citizen/worker confirms → referral completes.

Use clearly labelled demo records for providers and schemes where real data cannot be verified in time.

## 2. Phase 0: Team decisions and setup (Approved)

Goal:
Resolve blockers before coding.

Approved decisions:
- **Mysuru localities**: `Saraswathipuram`, `Vijayanagar`, `Kuvempunagar`, `Jayanagar`, `Nazarbad`, `Gokulam`, `Hebbal`, `Chamundipuram`, and `Other (Mysuru District)`.
- **Categories**: `food` and `medicine` for MVP, structured with an extensible category registry so `education`, `housing`, `pensions`, etc. can be added later without major restructuring.
- **Public vs. authenticated routes**: Public browsing of schemes and providers without login; Supabase Auth Email/Password authentication required for assessments, consent, referrals, and protected dashboards.
- **Verified vs. demo separation**: Curated schemes require official portal verification before being marked `verified` (`isDemo: false`); unverified/demo schemes and demo providers are explicitly flagged (`isDemo: true` / `verificationStatus: "needs_review"` or `"pending"`) and never displayed as officially verified.
- **Minimum screening questions**: Approved non-sensitive common + food/medicine questions stored in `needs/{needId}` (no diagnoses, prescriptions, ID numbers, or exact addresses).
- **Privileged demo accounts**: Seeded via a controlled offline script (`server/scripts/seed_demo.py`) linking `provider` users to `providers/{providerId}` and `health_worker` users to assigned cases.
- **AI explanation**: Optional `POST /api/v1/assistant/explain` with deterministic template fallback first and optional server-side LLM enhancement; Speech-to-Text deferred unless time permits.

Remaining setup tasks:
- Create Supabase project, enable Email/Password Auth, apply SQL schema & RLS migrations (`supabase/migrations/`), and restrict access.
- Prepare `.env.example` files (frontend & backend) and `.gitignore`.

Files:
- Documentation files (updated).
- `.env.example`
- `.gitignore`

Prerequisites:
- Team approval of PRD assumptions (Completed).

Tests:
- Confirm team members can access the repository and Supabase project as intended.

Completion:
- Decisions recorded; credentials are not shared in source control.

## 3. Phase 1: Project foundation

Goal:
Create a runnable React and Flask project.

Tasks:
- Create frontend and backend folders.
- Add React, Tailwind and routing.
- Add Flask application factory or organized app entry point.
- Add health endpoint.
- Add environment configuration.
- Add linting/formatting and basic test commands.
- Create shared page shell and navigation placeholders.

Likely files:
- `client/src/app/*`
- `client/src/components/*`
- `server/app/*`
- `server/run.py`
- package and requirements files.

Tests:
- Frontend starts.
- Backend starts.
- `GET /api/v1/health` succeeds.
- No secrets committed.

Completion:
- Both apps run locally with documented commands.

## 4. Phase 2: Supabase authentication and role foundation

Goal:
Securely identify users and roles.

Tasks:
- Configure Supabase Authentication.
- Add frontend sign-in flow.
- Verify Supabase JWTs in Flask.
- Load trusted role/profile.
- Add role-aware navigation.
- Provision demo admin/provider/worker roles through a controlled method.

Tests:
- Valid token accepted.
- Missing/invalid token rejected.
- Citizen cannot access admin endpoints.
- Client cannot assign itself admin role.

Completion:
- Protected API works and unauthorized access is rejected.

## 5. Phase 3: Needs assessment

Goal:
Allow citizens to submit food or medicine needs.

Tasks:
- Build category selection.
- Build minimum approved questionnaire.
- Add input validation.
- Save needs through Flask to Supabase PostgreSQL.
- Add citizen needs list/detail.

Tests:
- Valid food need saved.
- Valid medicine need saved.
- Invalid category rejected.
- User cannot read another user's need.

Completion:
- Citizen can submit and review their own need.

## 6. Phase 4: Scheme catalogue and rules

Goal:
Show reliable scheme information and explain potential matches.

Tasks:
- Create scheme data structure.
- Add admin-managed scheme records or controlled seed process.
- Add source and verification metadata.
- Implement deterministic rule evaluator.
- Implement potential match, criteria not met and insufficient information states.
- Build scheme list and detail pages.

Tests:
- Matching criteria returns expected state.
- Missing information returns unknown/insufficient state.
- LLM is not used for eligibility.
- Scheme source and verification date are displayed.

Completion:
- Food/medicine screening can show sourced scheme guidance without claiming official approval.

## 7. Phase 5: Provider directory and matching

Goal:
Find relevant local providers.

Tasks:
- Create provider records.
- Add verification and demo labels.
- Add category and district filters.
- Implement basic locality/distance ranking.
- Build provider list.
- Add Leaflet map with list fallback.

Tests:
- Inactive/unapproved provider excluded from verified results.
- Category filtering works.
- Missing coordinates do not break list results.
- Demo records are visibly labelled.

Completion:
- Citizen can find suitable approved/demo-labelled local support options.

## 8. Phase 6: Consent and referral workflow

Goal:
Create secure, trackable referrals.

Tasks:
- Build consent summary.
- Record and list consents (`POST /consents`, `GET /consents`, `POST /consents/{id}/withdraw`).
- Create referral with idempotency protection.
- Build provider incoming referral view.
- Implement accept/decline and eligible pre-delivery cancel (`POST /referrals/{id}/cancel`).
- Implement provider delivery claim.
- Implement recipient/worker confirmation.
- Add referral event history.
- Offer alternative provider after decline.

Tests:
- No referral without consent.
- Wrong provider cannot accept referral.
- Duplicate request does not create duplicate referral.
- Invalid status transition rejected.
- Referral cannot complete with only one confirmation.
- Citizen cannot read another user's referral.

Completion:
- End-to-end referral workflow passes tests.

## 9. Phase 7: AI explanation and language

Goal:
Improve accessibility without making AI authoritative.

Tasks:
- Add optional server-side LLM adapter.
- Pass only approved scheme/provider content.
- Add source-aware explanation response.
- Add Kannada/English UI strings.
- Add manual text fallback.
- Add speech-to-text only if time and provider access permit.

Tests:
- LLM unavailable fallback works.
- Output does not change rules-engine result.
- No API key appears in browser bundle.
- Kannada UI is readable and reviewed.

Completion:
- AI explanation is useful, bounded and optional.

## 10. Phase 8: Admin and health-worker workflows

Goal:
Support catalogue maintenance and assisted access.

Tasks:
- Admin scheme CRUD.
- Admin provider CRUD and verification state.
- Health-worker assisted screening.
- Assigned case view and permitted confirmation.
- Basic referral monitoring.

Tests:
- Non-admin cannot modify schemes/providers.
- Health worker sees only authorized cases.
- Provider verification changes are recorded.

Completion:
- Admin can maintain demo content and workers can assist within assigned permissions.

## 11. Phase 9: QA, demo and release

Goal:
Prepare a stable demonstration.

Tasks:
- Run all backend and frontend tests.
- Test the full citizen-to-completion journey.
- Test mobile and desktop layouts.
- Test Kannada and English.
- Check consent and role isolation.
- Check source/verification labels.
- Check demo data labels.
- Verify deployment environment variables.
- Prepare fallback screenshots or local demo if external services fail.

Completion:
- Demo can be repeated reliably without fabricated status or unverified claims.

## 12. Suggested time allocation

This is a planning guide, not a guarantee:

| Workstream | Suggested time |
|---|---:|
| Confirm decisions and project setup | 1.5 hours |
| Authentication and role foundation | 2 hours |
| Needs screening | 2 hours |
| Scheme catalogue and matching | 3 hours |
| Provider directory and map | 2.5 hours |
| Consent and referral workflow | 4 hours |
| Admin/provider views | 2 hours |
| AI explanation and language | 1.5 hours |
| Testing, fixes and demo | 5.5 hours |

If time is short, prioritize the end-to-end referral workflow and reliable scheme guidance. Make voice assistance and advanced AI explanation optional.

## 13. Recommended first task

Create the repository structure and get a minimal React frontend and Flask health endpoint running locally. Do not start by implementing all screens or AI functionality.
