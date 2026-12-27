# Malayalam Speech Corpus Constitution

## Core Principles

### I. Informed Consent and Contributor Privacy

- The server MUST require sign-in and current, explicit consent before accepting
  a recording. Store the consent version and timestamp with each recording.
- The app MUST explain what is collected, what profile fields are optional,
  what becomes public, and what deletion cannot undo in older releases or
  third-party copies. It MUST offer recording and account deletion and honor
  removals in the next dataset release.
- Exports MUST use a tested metadata allowlist and randomly assigned, stable
  speaker IDs. Never export emails or internal account IDs. Names MUST appear
  only in a separate credits file and only with explicit opt-in.

### II. Review Before Publication

- The app MUST let volunteers read Malayalam sentences aloud and review one
  another's recordings. Contributors MUST NOT review their own clips or vote on
  a clip more than once; the database MUST enforce vote uniqueness.
- The Hugging Face publisher MUST export only consented, approved recordings
  that are neither hidden nor deleted. Releases MUST be versioned and
  rerunnable without duplicates. A recording MUST NOT be marked published
  until the upload succeeds.
- Every published sentence source MUST have provenance, a license compatible
  with the dataset's open license, and any required attribution. The README,
  FAQ, and dataset card MUST identify Gonaj's project as separate from
  Swathanthra Malayalam Computing's project and credit it as inspiration.

### III. One Accessible, Bilingual Design System

- Every page and component MUST use shared design tokens and conventions for
  typography, layout, navigation, controls, and interaction states. Extend
  shared patterns rather than defining competing page-specific variants.
- Contributor flows MUST be mobile-first and work at 360 px without horizontal
  scrolling. Record and review MUST present one sentence or clip at a time
  and favor careful contributions over speed or volume.
- All user-facing text MUST be available in Malayalam and English, with
  correct language markup. The UI MUST meet WCAG 2.2 AA, including keyboard
  and screen-reader access, visible focus, and status cues beyond color alone.

### IV. Secure by Default

- Production MUST use HTTPS, secure sessions, and MFA for administrators.
  Authorization MUST be checked on the server for every protected action.
  Unpublished audio MUST remain private and be served only after ownership or
  review-eligibility checks.
- Audio uploads MUST be treated as untrusted: enforce size, duration, and
  content checks server-side; limit parser privileges and resources; and apply
  shared rate limits to sign-in, uploads, and voting.
- Secrets MUST NOT enter source control, logs, or exports. Production
  credentials MUST be scoped to the minimum required permissions; in particular,
  the publisher's token MUST be scoped to the target dataset repository.

### V. Documented and Verifiable Code

- All production code MUST be covered by current documentation. Document each
  module's purpose, public functions and interfaces, data contracts, and
  operational workflows. Document non-obvious invariants, side effects, and
  failure behavior where maintainers need them; do not restate obvious code.
- Changes MUST update affected documentation and tests in the same pull request.
  Automated coverage MUST include access control, review state transitions,
  vote uniqueness, deletion, export field allowlisting, and publishing
  idempotency.

## Monorepo and Architecture

- The codebase MUST be a single Git monorepo under Gonaj when published, with
  application source in separate top-level `backend/` and `frontend/`
  directories. The frontend owns pages, components, and browser assets; the
  backend owns authentication, authorization, persistence, audio processing,
  and publishing. Document the contract between them.
- The MVP baseline is Django, PostgreSQL, server-rendered pages, Docker Compose,
  and Caddy. A separate frontend stack is permitted only if an approved plan
  documents a requirement the server-rendered baseline cannot meet and how
  the alternative preserves the shared design and security rules.

## Development and Release Gates

- Plans and pull requests MUST identify affected principles and the checks or
  evidence used to verify them. CI MUST pass automated tests, dependency
  vulnerability checks, and Django deployment checks before merge.
- UI changes MUST be checked against the shared design in both languages.
  Before launch, confirm the recording and review flows on real iOS and Android
  devices, including microphone denial, failed uploads, and assistive technology.
- Before launch, verify a restore from encrypted off-site backups, test
  operational alerts, and have the consent text, privacy notice, and deletion
  process reviewed for applicable data protection obligations. Production
  MUST retain nightly encrypted off-site backups for 30 days and verify
  restores at least quarterly.
- Before the first public dataset release, verify the consent, license,
  attribution, metadata allowlist, and removal workflow. The dataset card MUST
  describe these terms and the limits of withdrawing already published data.

## Governance

- This constitution governs specifications, plans, implementation, and release
  decisions. Reviewers MUST verify compliance before merge or release and
  block changes that conflict with it.
- Amendments MUST be proposed in a pull request that explains the rationale,
  identifies affected workflows and artifacts, and provides a migration plan
  when existing work is affected. A project maintainer MUST approve amendments
  before they take effect.
- Use semantic versioning: MAJOR for incompatible removals or redefinitions,
  MINOR for new principles or materially expanded obligations, and PATCH for
  non-semantic clarifications. Preserve the original ratification date and
  update the amendment date when the text changes.

**Version**: 1.0.0 | **Ratified**: 2026-12-27 | **Last Amended**: 2026-12-27
