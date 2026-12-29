# Feature Specification: Public Information Site

**Feature Branch**: `main` (no feature branch created)

**Created**: 2026-12-27

**Status**: Draft

**Input**: Public Home, Malayalam contribution Guide, and FAQ for the Malayalam Speech Corpus; shared Malayalam/English design; monorepo, Docker Compose, and CI foundation. The community goal counter is out of scope.

## Clarifications

### Session 2026-12-27

- Q: What should happen to a visitor’s language choice when they return to the site or share a page link? → A: The header language switch saves the visitor’s choice by default. Explicit language-specific links retain their language and continue to work without cookies.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Learn about the corpus (Priority: P1)

As a visitor, I want to understand what Gonaj is building and find the Guide and FAQ before deciding whether to contribute.

**Why this priority**: A public introduction lets visitors make that decision without creating an account.

**Independent Test**: Open Home without a session and follow the links from the header and footer.

**Acceptance Scenarios**:

1. **Given** a signed-out visitor, **When** they open Home, **Then** they see the project name, its purpose, and how reading and peer review lead to an open dataset.
2. **Given** a signed-out visitor on any of the three pages, **When** they use either the header or footer, **Then** they can reach Home, the Guide, and the FAQ without signing in.

---

### User Story 2 - Understand publication and deletion (Priority: P1)

As a prospective or returning contributor, I want to know what will become public, which terms apply, and how to request deletion, so I can make an informed decision about sharing my voice.

**Why this priority**: Public release can outlast a contributor's participation.

**Independent Test**: Open the FAQ directly while signed out and locate the answers without interacting with a contribution workflow.

**Acceptance Scenarios**:

1. **Given** a signed-out visitor in either language, **When** they read the FAQ, **Then** they can distinguish collected information from published information and find the release process, dataset license and reuse terms, and deletion instructions and limits.
2. **Given** a visitor who knows Swathanthra Malayalam Computing's corpus, **When** they read the FAQ, **Then** they understand that Gonaj runs a separate, unaffiliated project and credits the earlier corpus as inspiration.

---

### User Story 3 - Learn how to contribute in either language (Priority: P2)

As a prospective contributor, I want a Malayalam-first Guide and a way to switch to English without losing my place in the site.

**Why this priority**: Volunteers can learn what is expected before signing in, in whichever language they read most comfortably.

**Independent Test**: Open the Guide on a 360 px viewport, use only the keyboard to activate the compact language switch, then navigate to the FAQ. Repeat with an explicit language URL while cookies are blocked.

**Acceptance Scenarios**:

1. **Given** no language preference, **When** a visitor opens the Guide, **Then** they see Malayalam instructions for recording and reviewing, with concrete examples of what makes a usable recording.
2. **Given** a visitor on any public page, **When** they switch languages and then follow another public navigation link, **Then** they stay on the same page when switching and see the chosen language on the next page.
3. **Given** a narrow screen or keyboard-only navigation, **When** a visitor reads the Guide and uses the shared controls in either language, **Then** text is readable without horizontal scrolling and focus remains visible.
4. **Given** a language-specific link, **When** a visitor opens it in a fresh browser or one with a different saved choice, **Then** the page opens in the link's language without changing that choice. When a returning visitor opens a link without a language, **Then** the page opens in the last language they saved on that browser.
5. **Given** a visitor who opens an explicit language-specific link, **When** cookies are unavailable, **Then** the same page opens in the link's language and public navigation retains that language.

---

### User Story 4 - Run and verify the public site from a fresh checkout (Priority: P2)

As a maintainer, I want a documented project foundation and automated checks, so I can run the site locally and review changes with confidence.

**Why this priority**: Future pages need a reusable foundation, not their own setup or release checks.

**Independent Test**: Follow the setup instructions from a clean checkout, open all three pages, and inspect the required checks on a pull request.

**Acceptance Scenarios**:

1. **Given** a fresh checkout with the documented prerequisites, **When** a maintainer follows the setup instructions, **Then** all three pages are reachable locally without production credentials.
2. **Given** a pull request, **When** required checks run, **Then** each reports its result and a failed required check prevents merging.

### Edge Cases

- Direct links to the Guide and FAQ work without cookies, an account, or a visit to Home first. If the link does not specify a supported language and there is no saved choice, show Malayalam.
- At 360 px, long Malayalam labels and the full project name wrap without clipping or obscuring the language switch.
- If a request to save a language is rejected, leave any existing preference unchanged and show an accessible error in the language of the page from which the visitor submitted it when that language is known.
- If a dataset release is not yet public, the site describes the planned publication and does not link to an unavailable release.
- The deletion answer covers older releases and copies others already downloaded; it does not promise to recall them.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Make Home (`/`), Guide (`/guide`), and FAQ (`/faq`) directly available without sign-in. Home MUST explain the corpus's purpose and summarize the read, review, and publish steps.
- **FR-002**: Use one reusable page layout across all three pages and for future pages. It MUST include a header with the full project name linking to Home, links to all three pages in the header and footer, a header language switch, and footer links to FAQ answers on privacy, deletion and licensing, plus the dataset when public.
- **FR-003**: Provide complete Malayalam and English versions of public content, shared labels, and language-switch errors. Keep the visitor on the same page when switching, and carry the selected language through subsequent public navigation. Each language version MUST have a shareable link that opens in that language, even without cookies or with a different saved choice. The compact, keyboard-accessible header language control MUST switch to the other language and remember it on the same browser by default; without a saved choice, default to Malayalam. The control's accessible name MUST explain the saving behavior while its visible label names only the destination language. Identify the language of each page and any passages in the other language for assistive technologies.
- **FR-004**: Use shared visual rules for typography, spacing, colour, and interaction states across the three pages. Pages MUST meet WCAG 2.2 AA, support keyboard navigation with visible focus, and be readable at 360 px without horizontal scrolling. Body text MUST be at least 16 px, with at least 1.7 line height for Malayalam and 1.5 for English.
- **FR-005**: Provide a Malayalam-first Guide with short instructions on recording and reviewing, including how to read the sentence as shown, avoid background noise, and check that a clip matches the text. Provide the same guidance in English. The Guide MUST not require submitting or reviewing a recording to read it.
- **FR-006**: In both FAQ languages, distinguish information collected for participation from information published. Explain that approved, consented recordings not hidden or deleted are published in versioned Hugging Face releases; describe the accompanying sentence and clip information, pseudonymous speaker IDs, and optional age group, gender, and dialect or district. State that email addresses and internal account IDs are not published and that names appear only in separate credits with opt-in.
- **FR-007**: In both FAQ languages, name and link [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/) as the dataset license. Explain in plain language that reuse requires attribution and that shared adaptations must use the same or a compatible license.
- **FR-008**: In both FAQ languages, give a verified Gonaj contact for requesting deletion without signing in. Explain that removal is applied to the next dataset release while earlier releases and third-party copies may retain the recording. The public site MUST not collect deletion requests itself.
- **FR-009**: Identify Gonaj as the operator and distinguish this project from the unaffiliated Swathanthra Malayalam Computing Malayalam Speech Corpus in both FAQ languages and the repository README, crediting it as inspiration.
- **FR-010**: Establish a single monorepo with top-level `backend/` and `frontend/` areas, documented responsibilities and a documented boundary between them. Provide a documented Docker Compose setup that runs the public site from a fresh checkout using sample local configuration and no real credentials.
- **FR-011**: Run automated tests, dependency vulnerability checks, and deployment configuration checks in CI on pushes and require successful checks before merging. Automated tests MUST cover signed-out access to all three public pages and switching languages without leaving the current page.

### Key Entities

- **Public page**: Home, Guide, or FAQ; each has a stable address, Malayalam and English content, and the same shared layout.
- **Dataset release**: A versioned publication of approved, consented clips and permitted metadata. Used here as a subject of public information, not created by this feature.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a signed-out walkthrough, all three pages open directly and each is reachable from the other two through both the header and footer. All six page/language combinations are readable at 360 px and 1280 px without horizontal scrolling, with keyboard access to public navigation and the language switch.
- **SC-002**: In a walkthrough with at least five first-time visitors, at least four reach the Guide from Home and identify one recording-quality tip in two minutes or less without help.
- **SC-003**: A bilingual content review verifies all five FAQ topics (collection, publication, license, deletion, and the distinction from SMC's corpus) in both languages. At least four of five first-time visitors can use the FAQ to identify how to request deletion and what cannot be recalled within two minutes.
- **SC-004**: One maintainer following only the checked-in instructions can open all three pages from a clean checkout within 15 minutes with prerequisites already installed. A verification change that fails a required check cannot be merged.

## Assumptions

- The public site can launch before the first dataset release. Unavailable contribution or dataset destinations are not shown as working links.
- Gonaj supplies and verifies the deletion contact before the site goes public. Production privacy and deletion obligations remain governed by the project constitution.
- This feature provides public information and a maintainable project foundation. Sign-in, consent capture, recording, reviewing, deletion processing, dataset publishing, and the community goal counter are out of scope.
