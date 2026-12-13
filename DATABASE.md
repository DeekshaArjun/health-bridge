# DATABASE.md
# HealthBridge AI: Supabase PostgreSQL Data Model

## 1. Database technology

Use Supabase PostgreSQL with Row Level Security (RLS), defined in `supabase/migrations/001_initial_schema.sql` and `supabase/migrations/002_rls_policies.sql`.

The backend accesses PostgreSQL using the Supabase service-role client strictly on the server. Protected business operations go through Flask so that authorization and business rules are consistently enforced.

## 2. Design principles

- Store only data needed for defined user journeys.
- Use UUID primary keys (`uuid`) and foreign-key constraints across related tables.
- Store timestamps in `timestamptz` (UTC ISO-8601 in API JSON).
- Do not duplicate sensitive data unnecessarily.
- Keep referral history as append-only events.
- Separate demo records from real records (`is_demo` flag + DB check constraint preventing demo records from being marked `verified`).
- Never treat a record as verified without verification metadata.

## 3. Collections

### 3.1 `users/{userId}`

| Field | Type | Required | Notes |
|---|---|---:|---|
| `displayName` | string | Yes | User-facing name |
| `phone` | string | Optional | Collect only if required |
| `email` | string | Optional | Supabase Auth identity may provide email |
| `role` | string | Yes | citizen, health_worker, provider, admin |
| `providerId` | string | Optional | Required when `role == "provider"`; links user to `providers/{providerId}` |
| `preferredLanguage` | string | Yes | `kn` or `en` |
| `district` | string | Yes | Initial value Mysuru |
| `locality` | string | Optional | Avoid precise address unless needed |
| `status` | string | Yes | active, disabled |
| `createdAt` | timestamp | Yes | Server timestamp |
| `updatedAt` | timestamp | Yes | Server timestamp |

Role changes must be controlled by trusted admin provisioning, not user self-editing.

### 3.2 `needs/{needId}`

| Field | Type | Required | Notes |
|---|---|---:|---|
| `userId` | string | Yes | Owner (citizen) |
| `category` | string | Yes | MVP: `food` or `medicine` (extensible category registry for future categories such as `education`, `housing`, `pensions`) |
| `district` | string | Yes | Mysuru for MVP |
| `locality` | string | Optional | One of the approved Mysuru localities or `Other (Mysuru District)` |
| `answers` | map | Yes | Approved non-sensitive fields (`ageGroup`, `rationCardType`, `hasStateHealthCard`, `urgency`, plus `foodSupportType`/`householdSize` or `medicineSupportType`/`hasDoctorPrescription`) |
| `priority` | string | Optional | Based on approved rules |
| `assignedWorkerIds` | array | Optional | UIDs of authorized health workers assigned to assist/follow up |
| `createdBy` | string | Yes | User or authorized worker ID |
| `createdAt` | timestamp | Yes | Server timestamp |
| `status` | string | Yes | active, closed |

Do not store diagnosis or detailed medical records. Medicine assistance screening should not ask the system to recommend treatment.

### 3.3 `schemes/{schemeId}`

| Field | Type | Required | Notes |
|---|---|---:|---|
| `name` | map / string | Yes | Official scheme name (`{ en, kn }` bilingual map or string) |
| `department` | map / string | Yes | Administering authority (`{ en, kn }` or string) |
| `category` | string | Yes | MVP: `food` or `medicine` (extensible to future welfare categories) |
| `description` | map / string | Yes | Plain-language description (`{ en, kn }` or string) |
| `authoritativeCriteriaText` | string | Yes | Unmodified official eligibility source wording (never overwritten by machine translation) |
| `eligibilityRules` | array | Yes | Versioned, structured criteria evaluated deterministically |
| `benefits` | array | Optional | Only source-confirmed details (supports `{ en, kn }` items) |
| `requiredDocuments` | array | Optional | Source-confirmed list (supports `{ en, kn }` items) |
| `applicationSteps` | array | Optional | Reviewed instructions (supports `{ en, kn }` items) |
| `officialUrl` | string | Yes | Official source/application page |
| `sourceTitle` | string | Yes | Source name |
| `lastVerifiedAt` | timestamp | Yes | Last checked |
| `verificationStatus` | string | Yes | `verified`, `needs_review`, `inactive` |
| `active` | boolean | Yes | Whether searchable/published in active results |
| `coverage` | string | Yes | `district`, `state`, `national` |
| `districts` | array | Yes | Applicable districts (e.g. `["Mysuru"]` or `["ALL"]` for state/national) |
| `isDemo` | boolean | Yes | Clearly separates demo/unverified content (`false` required for official verification badge) |
| `createdAt` | timestamp | Yes | Server timestamp |
| `updatedAt` | timestamp | Yes | Server timestamp |

Do not store or display unverified/demo scheme records as officially verified. A scheme is presented as officially verified only when both `verificationStatus == "verified"` and `isDemo == false`. Scheme rules must be reviewed and traceable to official source material.

### 3.4 `providers/{providerId}`

| Field | Type | Required | Notes |
|---|---|---:|---|
| `name` | map / string | Yes | Organization name (`{ en, kn }` or string) |
| `description` | map / string | Optional | Reviewed description (`{ en, kn }` or string) |
| `categories` | array | Yes | MVP: `food`, `medicine` (extensible category list) |
| `address` | string | Yes | Public service location |
| `district` | string | Yes | Mysuru |
| `locality` | string | Optional | Locality |
| `latitude` | number | Optional | Only if verified |
| `longitude` | number | Optional | Only if verified |
| `contactMethod` | map | Optional | Public contact details |
| `availabilityStatus` | string | Yes | available, unavailable, unknown |
| `availabilityUpdatedAt` | timestamp | Optional | Freshness |
| `verificationStatus` | string | Yes | verified, pending, rejected |
| `verificationNote` | string | Optional | Avoid storing unnecessary sensitive data |
| `verificationSource` | string | Optional | Evidence/reference |
| `isDemo` | boolean | Yes | Demo label |
| `active` | boolean | Yes | Whether searchable |
| `createdAt` | timestamp | Yes | Server timestamp |
| `updatedAt` | timestamp | Yes | Server timestamp |

A provider must not be displayed as verified unless an admin has completed and recorded the verification process.

### 3.5 `consents/{consentId}`

| Field | Type | Required | Notes |
|---|---|---:|---|
| `userId` | string | Yes | Person giving consent |
| `needId` | string | Yes | Related need |
| `providerId` | string | Yes | Intended recipient |
| `purpose` | string | Yes | Referral purpose |
| `sharedFields` | array | Yes | Exact data categories shared |
| `status` | string | Yes | granted, withdrawn |
| `grantedAt` | timestamp | Yes | Server timestamp |
| `withdrawnAt` | timestamp | Optional | Server timestamp |
| `recordedBy` | string | Yes | User or authorized worker |

Consent is specific to the referral purpose and provider. Do not reuse unrelated consent.

### 3.6 `referrals/{referralId}`

| Field | Type | Required | Notes |
|---|---|---:|---|
| `userId` | string | Yes | Citizen |
| `needId` | string | Yes | Related need |
| `providerId` | string | Yes | Assigned provider |
| `consentId` | string | Yes | Consent record |
| `category` | string | Yes | food or medicine |
| `status` | string | Yes | State enum below |
| `createdAt` | timestamp | Yes | Server timestamp |
| `updatedAt` | timestamp | Yes | Server timestamp |
| `acceptedAt` | timestamp | Optional | Provider acceptance |
| `declinedAt` | timestamp | Optional | Provider decline |
| `deliveredAt` | timestamp | Optional | Provider delivery claim |
| `completedAt` | timestamp | Optional | Dual confirmation complete |
| `idempotencyKey` | string | Yes | Prevent duplicate create |
| `assignedWorkerIds` | array | Optional | UIDs of authorized health workers permitted to follow up/confirm |
| `createdBy` | string | Yes | User or authorized worker |

Do not copy the entire screening answer map into a referral. Store only the minimum necessary referral information or reference the need record with strict access checks.

### 3.7 `referral_events/{eventId}`

| Field | Type | Required | Notes |
|---|---|---:|---|
| `referralId` | string | Yes | Parent referral |
| `actorId` | string | Yes | User/provider/worker ID |
| `actorRole` | string | Yes | Role at action time |
| `eventType` | string | Yes | SENT, ACCEPTED, DECLINED, etc. |
| `note` | string | Optional | Non-sensitive short note |
| `createdAt` | timestamp | Yes | Server timestamp |

Normal users must not edit or delete historical events.

### 3.8 `confirmations/{confirmationId}`

Canonical collection name (superseding `feedback_or_confirmations` in earlier drafts).

| Field | Type | Required | Notes |
|---|---|---:|---|
| `referralId` | string | Yes | Parent referral |
| `confirmedBy` | string | Yes | Actor ID |
| `confirmationType` | string | Yes | provider_delivery or recipient_received |
| `confirmedAt` | timestamp | Yes | Server timestamp |

Enforce one valid confirmation of each required type per referral, using transaction logic or deterministic document IDs.

### 3.9 `audit_logs/{auditId}`

For important administrative and sensitive actions if included in MVP:
- `actorId`
- `action`
- `resourceType`
- `resourceId`
- `createdAt`
- `requestId`

Do not put passwords, tokens, screening answers or unnecessary personal information in logs.

## 4. Relationships

```mermaid
erDiagram
    USERS ||--o{ NEEDS : creates
    NEEDS ||--o{ REFERRALS : leads_to
    USERS ||--o{ CONSENTS : grants
    PROVIDERS ||--o{ CONSENTS : receives
    CONSENTS ||--o{ REFERRALS : authorizes
    PROVIDERS ||--o{ REFERRALS : handles
    REFERRALS ||--o{ REFERRAL_EVENTS : records
    REFERRALS ||--o{ CONFIRMATIONS : requires
```

Schemes are matched against needs by application logic; a permanent many-to-many relationship is not required for the MVP.

## 5. Referral state machine

Allowed transitions:

- `SENT` → `ACCEPTED`
- `SENT` → `DECLINED`
- `ACCEPTED` → `DELIVERED_PENDING_CONFIRMATION`
- `DELIVERED_PENDING_CONFIRMATION` → `COMPLETED` only after both confirmations
- Eligible active states → `CANCELLED` only by an authorized action and documented rule

A provider cannot set a referral directly to `COMPLETED`.

## 6. Indexes

Composite and GIN indexes are defined in `supabase/migrations/001_initial_schema.sql`:
- `referrals` on `(user_id, created_at desc)` and `(provider_id, status, created_at desc)`, plus GIN on `assigned_worker_ids`.
- `needs` on `(user_id, created_at desc)`, plus GIN on `assigned_worker_ids`.
- `schemes` on `(category, verification_status, active)`, plus GIN on `districts`.
- `providers` on `(district, active, verification_status)`, `locality`, and GIN on `categories`.
- `consents` on `(user_id, granted_at desc)` and `(need_id, provider_id)`.
- `referral_events` on `(referral_id, created_at asc)`.

## 7. Validation and constraints

- Validate all document fields in Flask.
- Validate category enums.
- Validate district and coordinates.
- Validate official URLs.
- Reject unknown referral transitions.
- Verify all referenced records exist and are active.
- Verify consent belongs to the user, need and provider.
- Verify provider is assigned to the referral.
- Verify user owns the need/referral or has authorized worker access.
- Use server timestamps.
- Use idempotency keys for referral creation.

## 8. Ownership and authorization

- Citizen can read their own user, need, consent and referral records.
- Provider can read only referrals assigned to their provider identity.
- Health worker can access only assigned/authorized cases.
- Admin can manage scheme/provider catalogue and permitted operations.
- Role is derived from trusted server data.
- PostgreSQL RLS policies must deny unauthenticated access to private tables and block direct client writes to protected tables.

## 9. Sensitive data handling

- Avoid exact home address unless necessary.
- Do not store diagnosis or prescription details for this MVP.
- Do not send direct identifiers to the LLM.
- Keep contact details private and expose only when required by the consented referral.
- Never log authentication tokens or full sensitive screening responses.

## 10. Migration and seed strategy

Schema changes are versioned through SQL migrations in `supabase/migrations/`:
- Keep seed scripts separate from application runtime (`server/scripts/seed_demo.py`).
- Seed only clearly labelled demo records using deterministic UUID5 IDs and `slug` identifiers.
- Never seed fake providers as verified real organizations.
- Back up before destructive data changes.

## 11. Backup and recovery

For hackathon:
- Export or back up important demo data before major changes.
- Keep seed data reproducible.
- Restrict access to Supabase dashboard, service-role keys, and JWT secrets.

For production:
- Configure scheduled PostgreSQL backups according to the selected Supabase plan and operational requirements.
- Test restoration rather than assuming backups are usable.
