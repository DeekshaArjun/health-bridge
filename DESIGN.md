# DESIGN.md
# HealthBridge AI: Visual Design and UX Specification

## 1. Design purpose

Design a trustworthy, calm, accessible and mobile-first public-service experience. The interface should feel useful to citizens with different levels of digital literacy.

Avoid a generic analytics-heavy SaaS appearance. Prioritize clear language, readable information, visible next steps and confidence about what is verified.

## 2. Design principles

1. **Clarity before decoration:** Use plain labels and short explanations.
2. **Trust through evidence:** Show source, verification status and last-updated date.
3. **Consent is visible:** Explain what data is shared before the user confirms.
4. **One primary action:** Each screen should have a clear next step.
5. **Mobile first:** Core journeys must work on small screens.
6. **No false certainty:** Distinguish potential scheme matches from official decisions.
7. **Language inclusion:** Kannada and English must be equally considered.
8. **Accessible by default:** Never rely on colour alone to communicate status.

## 3. Visual direction

Use a civic-service and community-support visual language:
- Calm, welcoming and professional.
- Light neutral backgrounds.
- Deep blue for structure and trust.
- Teal/green for positive progress.
- Warm amber for attention and pending states.
- Red only for errors or destructive actions.
- Restrained use of gradients, shadows and decorative illustrations.

## 4. Colour tokens

Suggested initial tokens; validate contrast before release.

| Token | Suggested value | Usage |
|---|---|---|
| Primary | `#174A72` | Main actions, navigation |
| Primary dark | `#103650` | Hover/pressed states |
| Secondary | `#167C80` | Supporting actions |
| Success | `#237A4B` | Completed/confirmed |
| Warning | `#9A5B00` | Pending/attention |
| Danger | `#B42318` | Errors/destructive actions |
| Page background | `#F7F9FB` | Main background |
| Surface | `#FFFFFF` | Cards/forms |
| Text | `#17212B` | Primary text |
| Muted text | `#536271` | Secondary text |
| Border | `#D9E1E8` | Dividers and controls |

Do not use colour as the only status signal. Include text and, where useful, an icon.

## 5. Typography

- Use a readable sans-serif font with Kannada glyph support.
- Suggested family: Noto Sans / Noto Sans Kannada, with system fallback.
- Body text: 16px where practical.
- Supporting text: do not go below 14px for important content.
- Page title: 24–32px responsive.
- Section title: 18–22px.
- Form labels: 14–16px, medium weight.
- Use comfortable line height, especially for Kannada content.

## 6. Spacing and layout

Use a consistent 4px base spacing scale:
- 4px: compact icon/text gap.
- 8px: small component gap.
- 12px: compact card padding.
- 16px: standard spacing.
- 24px: section spacing.
- 32px: major section spacing.
- 40px+: page-level separation.

Use a centered content container with a readable maximum width. On mobile, use 16px horizontal page padding.

## 7. Navigation

### Citizen
- Home
- Find support
- My referrals
- Profile

Use a compact mobile navigation pattern. Keep the current location obvious.

### Provider
- Incoming referrals
- Active referrals
- Profile

### Health worker
- Assisted screening
- Assigned cases
- Follow-up

### Admin
- Overview
- Schemes
- Providers
- Referrals

Do not show navigation items the signed-in role cannot use.

## 8. Reusable components

Build reusable components rather than page-specific copies:

- `AppShell`
- `PageHeader`
- `LanguageSwitcher`
- `PrimaryButton`
- `SecondaryButton`
- `FormField`
- `SelectField`
- `RadioCard`
- `CheckboxField`
- `NeedCategoryCard`
- `SchemeCard`
- `SchemeSourceLabel`
- `EligibilityMatchSummary`
- `ProviderCard`
- `VerificationStatus`
- `DistanceLabel`
- `ConsentSummary`
- `ReferralStatusTimeline`
- `EmptyState`
- `ErrorState`
- `LoadingSkeleton`
- `ConfirmDialog`
- `AccessibleAlert`

Components must support keyboard interaction and clear focus states.

## 9. Key page layouts

### Landing page
- Short explanation of HealthBridge AI.
- Kannada/English selection.
- Clear “Browse schemes & providers” (public, no login required) and “Start assessment / Find support” (prompts login before saving assessment or creating referrals) actions.
- Brief privacy and service limitation note.
- Login/register action for personalized assessments, referrals, and role dashboards.

### Citizen dashboard
- Greeting without exposing sensitive details.
- “What help do you need?” primary section.
- Food and medicine category cards.
- Recent referral summary.
- Help and privacy information.

### Needs questionnaire
- One clear question or small related group at a time.
- Progress indicator.
- Explain why sensitive questions are needed.
- Back and continue controls.
- Review answers before submission.
- Do not preselect consent.

### Scheme results
Each scheme card should show:
- Scheme name.
- Department.
- Assistance category.
- Explicit verification badge distinguishing **Official Source Verified** (`verificationStatus: "verified"` and `isDemo: false`) from **Demo / Needs Official Verification** (`isDemo: true` or `verificationStatus: "needs_review"`). Never display an unverified or demo scheme as officially verified.
- Match state: possible match, criteria not met or insufficient information.
- Short reason.
- Verification date.
- “View details” action.

### Scheme details
- Plain-language summary.
- Official eligibility text or faithful summary.
- Benefits only where source confirms them.
- Required documents.
- Application steps.
- Official source link.
- Last verified date.
- Clear note that final eligibility/approval is decided by the authority.

### Provider results
- Provider name and category.
- Explicit verification label distinguishing **Verified Provider** from **Demo Provider (Simulated Availability)**.
- Location and approximate distance (labelled *"Approximate distance"*) if calculated.
- Availability and last-updated time.
- Contact or referral action (prompting sign-in and explicit consent before creating a referral).
- Map/list toggle.

### Consent page
- Name the provider.
- List the exact information to be shared.
- State the purpose.
- Explain withdrawal limitations.
- Require an unchecked explicit consent control.
- Provide a clear cancel option.

### Referral tracking
- Show status as text and timeline.
- Show timestamps.
- Explain next action.
- Distinguish provider delivery confirmation from citizen/worker confirmation.
- Do not show “completed” until both required confirmations exist.

### Provider dashboard
- Show assigned referrals only.
- Display minimum necessary information.
- Provide accept and decline actions.
- Require confirmation before changing status.
- Show delivery confirmation action only in valid states.

### Admin dashboard
- Simple counts and lists, not decorative charts.
- Clear verification and update workflows.
- Show source and last-verified date for schemes.
- Show evidence and verification state for providers.

## 10. Interaction rules

- Buttons must have clear action labels.
- Disable duplicate submission while a request is processing.
- Preserve user input after recoverable errors.
- Confirm irreversible or sensitive actions.
- Do not use automatic consent.
- Show success only after backend confirmation.
- For referral transitions, explain why an action is unavailable.
- Use restrained transitions; respect reduced-motion preferences.

## 11. Loading, empty and error states

Loading:
- Use skeletons for cards/lists.
- Use inline progress for form submissions.
- Keep button labels understandable, e.g. “Sending referral…”.

Empty:
- Explain why there are no results.
- Offer a safe next step, such as changing locality or contacting an appropriate public office.
- Do not invent a provider.

Error:
- Use plain language.
- Avoid displaying stack traces or sensitive backend details.
- Provide retry only when safe.
- For uncertain referral submission results, show “Checking status” rather than encouraging duplicate submission.

## 12. Responsive behaviour

- Mobile: single-column layout; bottom navigation where suitable.
- Tablet: two-column cards when space allows.
- Desktop: constrained content width; optional side navigation.
- Map: full-width on mobile with list alternative.
- Tables: convert to stacked cards on small screens.
- Forms: controls must be comfortably tappable.

## 13. Accessibility

- Aim for WCAG 2.2 AA.
- Semantic headings and form labels.
- Keyboard-accessible navigation and controls.
- Visible focus ring.
- Sufficient text/background contrast.
- Screen-reader announcements for status changes.
- Alt text for meaningful images.
- Error messages linked to relevant fields.
- Do not communicate meaning through colour alone.
- Support browser zoom and reduced motion.
- Verify Kannada font rendering and line wrapping.

## 14. Content and trust rules

Use terms such as:
- “Potentially matches the published criteria”
- “Check the official scheme page”
- “Provider information last updated…”
- “Demo provider” where applicable.

Avoid:
- “Guaranteed eligible”
- “Guaranteed benefit”
- “Government approved” unless explicitly evidenced.
- “Verified” without a documented verification process.

## 15. Design acceptance criteria

- Core citizen flow works at 360px width and desktop.
- Kannada and English layouts remain readable.
- Scheme source and verification date are visible.
- Consent details are readable before confirmation.
- Referral status is understandable without relying on colour.
- Provider verification and demo labels are unambiguous.
