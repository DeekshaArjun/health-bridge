# ARCHITECTURE.md
# HealthBridge AI: Application Architecture

## 1. Architecture goals

Build the simplest reliable architecture for a 24-hour hackathon MVP. Use a modular React frontend, Flask REST backend, Supabase Auth, and Supabase PostgreSQL.

Do not introduce microservices, queues, Kubernetes or complex infrastructure for the MVP.

## 2. Technology stack

| Layer | Technology | Reason |
|---|---|---|
| Frontend | React.js | Component-based web UI |
| Styling | Tailwind CSS | Consistent responsive styling |
| Routing | React Router | Page and role route handling |
| Backend | Python + Flask | Small REST API |
| Database | Supabase PostgreSQL | Managed relational database with RLS |
| Authentication | Supabase Auth | Managed JWT identity |
| Maps | Leaflet + OpenStreetMap | Map and provider locations |
| AI | Configurable LLM API | Explanation and language assistance |
| Voice | Optional Speech-to-Text | Accessibility enhancement |

Use stable, mutually compatible versions and record exact versions in package and dependency lock files.

## 3. High-level architecture

```mermaid
flowchart TD
    U[Citizen / Provider / Worker / Admin] --> FE[React + Tailwind]
    FE --> AUTH[Supabase Auth]
    FE --> API[Flask REST API]
    API --> VERIFY[Verify Supabase JWT]
    VERIFY --> AUTH
    API --> RULES[Rules and Matching Services]
    RULES --> FS[(Supabase PostgreSQL)]
    API --> LLM[Optional LLM Provider]
    FE --> MAP[Leaflet + OpenStreetMap]
```

The frontend must not write to protected PostgreSQL tables directly via PostgREST; all protected reads/writes go through Flask as the trusted data-access boundary, backed by PostgreSQL Row Level Security (RLS).

## 4. Main modules

### Frontend
- Authentication screens.
- Citizen journeys.
- Scheme catalogue and results.
- Provider search and map.
- Consent and referral flow.
- Provider dashboard.
- Health-worker dashboard.
- Admin dashboard.
- Shared UI and localization.

### Backend
- Authentication token verification.
- Role and ownership authorization.
- Needs and screening.
- Scheme catalogue and matching.
- Provider catalogue and matching.
- Consent management.
- Referral state machine.
- Admin operations.
- Optional AI explanation adapter.
- Audit/event recording.

## 5. Data flow

### Scheme recommendation
1. Frontend sends screening answers to Flask.
2. Flask validates the Supabase JWT access token.
3. Flask checks user permissions and validates input.
4. Scheme service retrieves active, approved scheme records.
5. Rules engine evaluates explicit criteria.
6. Response includes match state, matched/unknown criteria, source and verification date.
7. Frontend displays results and official links.

### Provider recommendation
1. Frontend sends need category and locality/coordinates where permitted.
2. Flask validates request and authorization.
3. Provider service retrieves approved providers for the category.
4. Matching service ranks by category fit, approximate distance and availability.
5. Frontend displays list and map results.

### Referral creation
1. User reviews provider and sharing summary.
2. User gives explicit consent.
3. Frontend sends referral request with an idempotency key.
4. Flask validates identity, ownership, provider state and consent.
5. Flask creates consent and referral records using a transaction or safe write strategy.
6. Provider sees the assigned referral only.
7. State transitions are checked server-side and recorded.

## 6. Authentication and authorization

- Supabase Auth (Email/Password for MVP) manages sign-in.
- Public read-only catalogue endpoints (`GET /api/v1/health`, `GET /api/v1/categories`, `GET /api/v1/schemes`, `GET /api/v1/schemes/{schemeId}`, `GET /api/v1/providers`, `GET /api/v1/providers/{providerId}`) do not require authentication, allowing citizens to browse schemes and local providers before signing in.
- All protected endpoints (needs assessments, personalized scheme matching, consents, referrals, and role dashboards) require a Supabase JWT sent as a Bearer token.
- Flask verifies the JWT (`SUPABASE_JWT_SECRET` / Supabase JWKS / Auth API) and obtains the trusted user ID (`sub` UUID).
- Role (and `providerId` when applicable) must come from trusted server-managed `public.users` rows or `app_metadata`, never from `user_metadata` or request body. Public self-registration defaults strictly to `citizen`.
- Every resource operation checks ownership or assignment.
- Admin, provider, and health-worker provisioning must not be self-service in the MVP (managed via controlled admin/seed provisioning).

## 7. API conventions

- Prefix: `/api/v1`
- JSON request/response bodies.
- Bearer token for protected routes.
- Consistent error format defined in `API.md`.
- Validate all input server-side.
- Use pagination for potentially large lists.
- Never expose `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_JWT_SECRET`, or LLM API keys to the browser.

## 8. Folder structure

```text
healthbridge-ai/
├── client/
│   ├── public/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── screening/
│   │   │   ├── schemes/
│   │   │   ├── providers/
│   │   │   ├── referrals/
│   │   │   ├── citizen/
│   │   │   ├── provider/
│   │   │   ├── worker/
│   │   │   └── admin/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── locales/
│   │   ├── styles/
│   │   └── main.jsx
│   ├── package.json
│   └── .env.example
├── server/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── auth/
│   │   ├── validation/
│   │   ├── models/
│   │   ├── integrations/
│   │   └── config.py
│   ├── tests/
│   ├── requirements.txt
│   ├── run.py
│   └── .env.example
├── docs/
│   ├── PRD.md
│   ├── DESIGN.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── API.md
│   ├── AGENTS.md
│   └── IMPLEMENTATION_PLAN.md
├── .gitignore
└── README.md
```

Note: In the current repository layout, project documentation markdown files sit at the repository root alongside `client/` and `server/`. The coding agent may adjust file names to match framework conventions, but must preserve module boundaries and an extensible category registry (so future categories such as education, housing, or pensions can be added through category configuration and scheme rules without restructuring routes or collections).

## 9. Database interaction

- Use PostgreSQL through server-side repository functions (via Supabase service-role client) for protected business data.
- Keep direct database mutations out of React feature components.
- Use UTC server timestamps and PostgreSQL UUID primary keys with foreign-key constraints.
- Keep `referral_events` append-only from normal user flows.

Detailed schema is in `DATABASE.md`.

## 10. AI architecture

AI is optional for core operation. The app must still work if the LLM service is unavailable.

- Rules engine handles eligibility and priority using structured category/rule definitions (extensible beyond `food` and `medicine`).
- Matching service ranks providers and schemes.
- `POST /api/v1/assistant/explain` implements a **deterministic template fallback first** (producing plain-language English/Kannada summaries directly from approved scheme/provider fields) and optionally enhances explanations via a server-side LLM API with a short timeout when `LLM_API_KEY` is configured.
- Pass only the minimum necessary information (approved record fields and target language) to the LLM.
- Avoid sending direct identifiers or unnecessary sensitive screening answers.
- Treat LLM output as untrusted text.
- Do not allow LLM output to trigger authorization, eligibility decisions or referral state changes.
- Use structured source records and cite/display official links in the UI.
- Speech-to-Text is deferred unless core MVP flows and tests finish early.

## 11. External services

### Supabase
- Supabase Auth for identity.
- Supabase PostgreSQL (with SQL migrations and RLS in `supabase/migrations/`) for data.
- Server-side `supabase` Python client and `PyJWT` on Flask.

### OpenStreetMap
- Leaflet renders maps.
- Respect tile provider usage policies.
- Do not assume unlimited production tile capacity.
- If map tiles fail, retain a usable provider list.

### LLM
- Configurable server-side integration.
- Timeouts and graceful fallback.
- No client-side API key.

### Speech-to-Text
- Optional for MVP.
- Must have a manual text-entry fallback.
- Do not record or retain audio unless explicitly needed and disclosed.

## 12. Environment configuration

Frontend variables:
- `VITE_API_BASE_URL`
- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_ANON_KEY`

The Supabase anon key is a public browser key; security still depends on PostgreSQL Row Level Security policies and Flask backend authorization.

Backend variables:
- `FLASK_ENV`
- `PORT`
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- `LLM_API_KEY` (optional)
- `LLM_MODEL` (optional)
- `CORS_ORIGINS`
- `APP_ENV`

Never commit real values. Provide `.env.example` with placeholders only.

## 13. Error handling and logging

- Return safe, consistent API errors.
- Log request IDs and operational errors.
- Do not log passwords, tokens, full screening answers, medical details or private contact details.
- Handle external provider timeout and unavailable responses.
- Do not convert an uncertain result into success.
- Use structured server logs.

## 14. Security boundaries

- Browser is untrusted.
- All protected actions are authorized on the backend.
- Verify Supabase JWTs for every protected API.
- Validate user ownership and provider assignment.
- Protect admin endpoints.
- Restrict CORS to approved origins.
- Use rate limits on authentication-adjacent and AI endpoints where feasible.
- Validate and sanitize displayed text.
- Do not allow a client to set referral status arbitrarily.
- Use PostgreSQL Row Level Security (RLS) to deny unintended direct client access or writes.

## 15. Testing

- Frontend component and journey tests.
- Backend unit tests for rules and matching.
- API integration tests for auth and permissions.
- Referral state transition tests.
- Tests for consent enforcement.
- Tests for provider isolation.
- Manual responsive and Kannada checks.

## 16. Deployment

For hackathon:
- Deploy React frontend to an approved static hosting platform.
- Deploy Flask backend to a simple managed Python hosting service.
- Use a dedicated Supabase project.
- Configure production environment variables in hosting settings.
- Use HTTPS.
- Restrict CORS.
- Keep demo and real records clearly separated.

Future scalability should be considered only after the MVP is demonstrated and measured.
