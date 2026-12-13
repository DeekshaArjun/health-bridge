# API.md
# HealthBridge AI: REST API Contract

## 1. Conventions

Base path: `/api/v1`

- JSON request and response bodies.
- Public read-only catalogue endpoints (`GET /health`, `GET /schemes`, `GET /schemes/{schemeId}`, `GET /providers`, `GET /providers/{providerId}`) do not require authentication and never return private user data.
- All protected endpoints (`/me`, `/needs`, `/schemes/match`, `/consents`, `/referrals`, `/assistant/explain`, `/admin/*`) require `Authorization: Bearer <Supabase access token>`.
- Flask verifies the Supabase JWT (`SUPABASE_JWT_SECRET` / JWKS / Auth API).
- All protected operations enforce role, ownership and assignment checks server-side.
- Use UTC ISO-8601 timestamps in API responses.
- Never return secrets or internal stack traces.

## 2. Standard success response

```json
{
  "data": {},
  "meta": {
    "requestId": "request-id"
  }
}
```

For lists:

```json
{
  "data": [],
  "meta": {
    "nextCursor": null,
    "requestId": "request-id"
  }
}
```

## 3. Standard error response

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Please check the information and try again.",
    "details": [],
    "requestId": "request-id"
  }
}
```

Do not expose private database details or stack traces.

Common HTTP statuses:
- `400` invalid request.
- `401` missing or invalid authentication.
- `403` authenticated but not authorized.
- `404` resource not found or not visible to caller.
- `409` conflict or invalid state transition.
- `429` rate limit exceeded.
- `500` unexpected server error.
- `503` required dependency temporarily unavailable.

## 4. Authentication

Protected request header:

```http
Authorization: Bearer SUPABASE_ACCESS_TOKEN
```

The backend must:
1. Verify token signature and expiry.
2. Obtain UID from verified token.
3. Load trusted role/profile.
4. Authorize the requested operation.
5. Never trust UID or role supplied in the request body as proof of identity.

## 5. Endpoints

### Health

`GET /health`

Purpose: deployment health check. No private data.

### Current user

`GET /me`

Purpose: return authenticated user's permitted profile fields.

`PATCH /me`

Purpose: update permitted profile fields such as display name and preferred language. Role and status are not user-editable.

### Needs

`POST /needs`

Purpose: create a food or medicine needs assessment (MVP categories `food` and `medicine`, structured via an extensible category registry). An authorized `health_worker` may supply `citizenId` when creating an assisted assessment on behalf of a citizen (`createdBy` records the worker UID).

Example request:

```json
{
  "category": "food",
  "district": "Mysuru",
  "locality": "Saraswathipuram",
  "answers": {
    "ageGroup": "18_to_59",
    "rationCardType": "bpl_or_antyodaya",
    "hasStateHealthCard": "unsure",
    "urgency": "this_week",
    "foodSupportType": "dry_rations",
    "householdSize": "2_to_4"
  }
}
```

The fields above represent the approved Phase 0 minimum non-sensitive screening schema (no diagnoses, prescriptions, government ID numbers, or exact street addresses).

`GET /needs`

Purpose: list the caller's needs, or authorized assigned cases for a health worker.

`GET /needs/{needId}`

Purpose: retrieve a permitted need record.

### Scheme catalogue

`GET /schemes` *(Public, no login required)*

Query parameters:
- `category`
- `district`
- `includeDemo` (`true` or `false`, defaults to `false` unless explicitly requested or in demo mode; demo/unverified records always return `isDemo` and `verificationStatus` so the UI never displays them as officially verified)
- `limit`
- `cursor`

Purpose: list active scheme information with source, `isDemo`, and verification metadata (`verified` vs. `needs_review`).

`GET /schemes/{schemeId}` *(Public, no login required)*

Purpose: retrieve scheme details, including `authoritativeCriteriaText`, `officialUrl`, `sourceTitle`, `lastVerifiedAt`, `verificationStatus`, and `isDemo`.

`POST /schemes/match` *(Authenticated)*

Purpose: evaluate answers against approved deterministic scheme rules. Accepts either `{ "needId": "..." }` or `{ "category": "food", "district": "Mysuru", "answers": { ... } }`.

Example request:

```json
{
  "category": "food",
  "district": "Mysuru",
  "answers": {
    "rationCardType": "bpl_or_antyodaya"
  }
}
```

Example response:

```json
{
  "data": {
    "results": [
      {
        "schemeId": "scheme-example",
        "matchStatus": "INSUFFICIENT_INFORMATION",
        "matchedCriteria": [],
        "unknownCriteria": ["required criterion"],
        "sourceUrl": "https://official.example",
        "lastVerifiedAt": "2026-12-01T00:00:00Z"
      }
    ]
  }
}
```

The example is illustrative, not a real scheme or URL. Do not seed it as a real scheme.

Allowed match statuses:
- `POTENTIAL_MATCH`
- `CRITERIA_NOT_MET`
- `INSUFFICIENT_INFORMATION`
- `NEEDS_REVIEW`

### Providers

`GET /providers` *(Public, no login required)*

Query parameters:
- `category`
- `district`
- `locality`
- `latitude`
- `longitude`
- `includeDemo` (`true` or `false`; demo providers are returned only with explicit `isDemo: true` and `verificationStatus != "verified"`)
- `limit`
- `cursor`

Purpose: list approved providers. Only include `verificationStatus == "verified" && isDemo == false` providers in verified results; clearly label demo records when `includeDemo=true`.

`GET /providers/{providerId}` *(Public, no login required)*

Purpose: retrieve public provider details that are safe to disclose, including `isDemo` and `verificationStatus`.

### Consent

`GET /consents` *(Authenticated)*

Purpose: list the authenticated citizen's granted and withdrawn consent records so they can review and manage future sharing.

`POST /consents` *(Authenticated)*

Purpose: record explicit consent for a specific provider referral.

Example request:

```json
{
  "needId": "need-id",
  "providerId": "provider-id",
  "purpose": "Request food assistance referral",
  "sharedFields": ["needCategory", "locality"]
}
```

The backend must verify that the user owns the need and that the listed fields are allowed.

`POST /consents/{consentId}/withdraw`

Purpose: withdraw consent for future sharing where possible. Do not claim that information already received by a provider can be recalled.

### Referrals

`POST /referrals`

Purpose: create a referral after valid consent.

Headers:
- `Idempotency-Key: unique-client-generated-key`

Example request:

```json
{
  "needId": "need-id",
  "providerId": "provider-id",
  "consentId": "consent-id"
}
```

`GET /referrals`

Purpose: list the caller's referrals or provider's assigned referrals.

`GET /referrals/{referralId}`

Purpose: retrieve a referral the caller is authorized to view.

`POST /referrals/{referralId}/accept`

Purpose: assigned provider accepts a referral.

`POST /referrals/{referralId}/decline`

Purpose: assigned provider declines a referral. A short non-sensitive reason may be included.

`POST /referrals/{referralId}/mark-delivered`

Purpose: assigned provider records that assistance was delivered. This moves the referral to pending recipient confirmation, not completed.

`POST /referrals/{referralId}/confirm-received`

Purpose: citizen or authorized health worker confirms receipt.

The backend closes the referral only when both provider delivery and recipient/worker confirmation exist.

`POST /referrals/{referralId}/cancel`

Purpose: authorized citizen, assigned health worker, or admin cancels a referral in eligible pre-delivery states (`SENT` or `ACCEPTED`) and appends a `CANCELLED` referral event.

### Admin

`POST /admin/schemes`

`PATCH /admin/schemes/{schemeId}`

`POST /admin/providers`

`PATCH /admin/providers/{providerId}`

`GET /admin/referrals`

All admin endpoints require trusted admin authorization.

## 6. AI explanation endpoint

`POST /assistant/explain`

Purpose: explain already retrieved and approved scheme/provider information.

Example request:

```json
{
  "language": "kn",
  "question": "Explain this scheme in simple language",
  "contextIds": ["scheme-id"]
}
```

Rules:
- Backend retrieves approved records.
- Send minimum necessary context (approved record fields and target language; zero PII or raw screening answers).
- Do not send unnecessary personal identifiers.
- LLM cannot change eligibility results or referral state.
- Return source references with explanations (`officialUrl`, `sourceTitle`, `lastVerifiedAt`, `isDemo`, `verificationStatus`).
- Return a deterministic template summary (`mode: "fallback"`) whenever the LLM is unconfigured, unavailable, or times out (`mode: "llm"` when generated by the LLM).

## 7. Validation

- Validate all enum values and required fields.
- Validate district and supported categories.
- Validate URL scheme and source.
- Validate coordinate ranges.
- Validate ownership and provider assignment.
- Validate consent association.
- Validate referral state transitions.
- Reject unexpected fields where practical.

## 8. Pagination and filtering

Use cursor pagination for scheme, provider and referral lists where required. Set a conservative default page size and maximum page size. Do not retrieve entire collections for dashboard rendering.

## 9. Rate limiting

Apply reasonable limits to:
- Login-adjacent application endpoints.
- Screening submission.
- AI explanation.
- Provider search.
- Referral creation.

Use idempotency for referral creation. Avoid automatic retries for non-idempotent operations unless protected by an idempotency key.

## 10. External services and environment variables

Backend variables:
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- `LLM_API_KEY` (optional)
- `LLM_MODEL` (optional)
- `CORS_ORIGINS`
- `APP_ENV`
- `PORT`

Frontend Supabase web configuration uses `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` and must never contain `SUPABASE_SERVICE_ROLE_KEY` or `SUPABASE_JWT_SECRET`.

## 11. Privacy and failure handling

- Return only fields required by the caller's role.
- Do not reveal whether another user's private record exists.
- Do not log tokens or sensitive screening data.
- Handle LLM timeouts with a deterministic fallback.
- Handle map failures by retaining the provider list.
- If referral creation times out, client should query using idempotency key/status before attempting a new referral.
- Never report a successful referral unless the backend confirms it.
