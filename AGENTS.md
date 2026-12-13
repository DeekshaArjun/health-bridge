# AGENTS.md
# HealthBridge AI: Coding Agent Rules

These instructions apply to all AI coding agents working in this repository.

## 1. Source of truth

Read and follow:
1. `PRD.md`
2. `DESIGN.md`
3. `ARCHITECTURE.md`
4. `DATABASE.md`
5. `API.md`
6. `IMPLEMENTATION_PLAN.md`

If documents conflict, stop and identify the conflict. Do not silently choose a new requirement or technology.

## 2. Inspect before changing

- Inspect the existing folder structure and relevant files before editing.
- Identify existing patterns and dependencies.
- Do not overwrite working code without a reason.
- Explain the intended approach before substantial changes.
- Ask the team when a blocking requirement is ambiguous.

## 3. Scope discipline

- Implement only the requested task.
- Keep changes small and reviewable.
- Do not add unrelated features.
- Do not redesign the architecture without approval.
- Do not add microservices or infrastructure not specified in the architecture.
- Do not expand MVP categories beyond food and medicine without approval.

## 4. Code quality

- Use clear, descriptive names.
- Keep functions focused.
- Prefer readable code over clever abstractions.
- Avoid duplicate logic.
- Follow established formatting and lint rules.
- Remove dead code only when directly relevant.
- Add comments for non-obvious business rules, not obvious syntax.

## 5. Frontend rules

- Use shared components from the design system.
- Keep API calls in feature service modules, not scattered through components.
- Keep role-based route guards for user experience, but never rely on them for security.
- Provide loading, empty, success and error states.
- Support Kannada and English for core flows.
- Make forms keyboard accessible and label every field.
- Never display fake success before the backend confirms it.
- Do not put secret API keys in frontend code or Vite environment variables.

## 6. Backend rules

- Keep routes thin; put business logic in services.
- Validate every request on the server.
- Verify Supabase JWT access tokens on protected routes.
- Derive identity and role from trusted server-side verification.
- Check ownership and provider assignment on every protected resource operation.
- Use consistent API errors.
- Do not expose stack traces to clients.
- Do not trust client-supplied status, role, user ID or eligibility decisions.

## 7. AI and eligibility rules

- Deterministic rules evaluate scheme criteria.
- The LLM explains approved information only.
- The LLM must never decide official eligibility or approval.
- Never invent schemes, benefits, deadlines, documents or official URLs.
- Treat model output as untrusted.
- Provide a non-AI fallback.
- Minimize personal data sent to external AI services.

## 8. Consent and referral rules

- A referral cannot be created without valid consent for the specific purpose and provider.
- Share only the fields explicitly disclosed and consented to.
- Providers can access only assigned referrals.
- Only assigned providers can accept or decline.
- Provider delivery confirmation is not final completion.
- Require recipient or authorized worker confirmation as specified.
- Enforce valid transitions on the backend.
- Use idempotency to prevent duplicate referral creation.
- Record status history.

## 9. Database rules

- Follow `DATABASE.md`.
- Use repository functions for PostgreSQL access.
- Do not make broad direct client writes to protected collections.
- Use server timestamps.
- Validate document relationships.
- Do not change schema without updating documentation and tests.
- Do not seed demo providers as verified real providers.
- Do not put secrets or unnecessary sensitive data in documents or logs.

## 10. Security and secrets

- Never hardcode credentials, tokens or API keys.
- Never commit `.env`, service-account JSON or private keys.
- Maintain `.env.example` with placeholders only.
- Apply least privilege.
- Validate and safely render user-provided content.
- Do not weaken authorization to make a test pass.
- Do not log passwords, tokens or sensitive screening answers.

## 11. Testing

- Add tests for new business logic.
- Test both allowed and denied access.
- Test consent enforcement.
- Test referral state transitions.
- Test provider isolation.
- Test missing and invalid input.
- Run relevant tests after changes.
- Investigate failures; do not delete or skip tests to hide failures.

## 12. Dependencies

- Inspect whether an existing dependency already solves the problem.
- Add only necessary packages.
- Explain why a new dependency is needed.
- Avoid unnecessary upgrades during feature work.
- Update lock files when dependencies change.

## 13. Documentation

- Update relevant docs when API, data model, environment variables or behaviour changes.
- Keep setup instructions accurate.
- Document assumptions and manual configuration.
- Distinguish implemented features from planned features.

## 14. Git and change discipline

- Do not delete user work.
- Do not rewrite unrelated files.
- Do not force-push or rewrite shared history.
- Keep commits focused and descriptive.
- Do not commit secrets, local databases, build output or temporary files.
- Review the final diff before reporting completion.

## 15. Completion report

For each task, report:
- What was implemented.
- Files changed.
- Tests run and results.
- Manual setup still required.
- Known limitations.
- Any decisions requiring team approval.

Do not claim a feature works unless it has been run or tested.
