# Feature Specification: Language Configuration Clean-up

**Feature Branch**: `main` (no feature branch created)

**Created**: 2027-01-01

**Status**: Draft

**Input**: User description: "**Clean-up:** one language list in settings, default from `LANGUAGE_CODE`, no `"en" if … else "ml"` logic, one settings entry per language, a "how to add a language" doc. Fix the error text: "Malayalam Speech Corpus" shown only in English, "Home / മുഖം", and the "Malayalam or English save button" message. **A design note in `architecture.md` on how to add languages later**"

## Constitution Alignment

- **Principle III (Bilingual design)**: The language-switch error page currently shows English-only and mixed-language text. This change fixes that so every user-facing string on it is in the visitor's current language.
- **Principle V (Documented and verifiable code)**: This change updates the contributor and architecture docs, and the tests that cover language handling, in the same change.
- **Principle VII (MVP admission) and Monorepo and Architecture (no unjustified complexity)**: The site still supports exactly the two MVP interface languages, Malayalam and English, and keeps its two-way language switch. This change adds no new feature or corpus language. It removes duplicated language settings and fixes text that breaks a current requirement.

## Clarifications

### Session 2027-01-01

- Q: When the language configuration is invalid (default not in the list, or a duplicate code), where must it be caught? → A: Both: the site fails whenever its settings load (including the production web server, tests, and management commands), and the same problem is reported through the configuration checks that CI runs.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See language-switch errors fully in my language (Priority: P1)

A visitor whose language change fails sees an error page. This happens when the form is reused after a long delay, when it is submitted incorrectly, or when it is opened directly. Every piece of text on that page, including the site name, the explanation, and the link back home, must be in the visitor's current language. The explanation must not assume which languages the site offers.

**Why this priority**: This is the only user-visible defect in scope. It breaks the current bilingual requirement, and it must be fixed before the public site launches.

**Independent Test**: Trigger each language-switch error (wrong request type, invalid choice, expired form) once in Malayalam and once in English. Check that the page title, site name, explanation, and home link are all in that language and that the page is marked with that language.

**Acceptance Scenarios**:

1. **Given** a visitor viewing the site in Malayalam, **When** a language change fails for any reason, **Then** the error page shows the site name, title, explanation, and home link only in Malayalam.
2. **Given** a visitor viewing the site in English, **When** a language change fails for any reason, **Then** the error page shows the site name, title, explanation, and home link only in English.
3. **Given** a visitor submits an unsupported language choice, **When** the error page explains what to do, **Then** the message tells them to use the site's language button without naming particular languages.
4. **Given** any language-switch error page, **When** the visitor follows the home link, **Then** they reach the home page in the same language as the error page.

---

### User Story 2 - Maintain the interface-language list in one place (Priority: P2)

A maintainer who needs to change the interface languages, their display names, or the default language changes each fact in exactly one place. All pages, the language switch, language validation, and the fallback for first-time visitors then follow that change.

**Why this priority**: This follows the project rule that each setting has a single source. It removes the duplication that would otherwise make a future language change silently fail. Visitors see no difference.

**Independent Test**: In a test environment, change the default language in the `LANGUAGE_CODE` setting, or change a language's display name in its single entry. Check that the fallback language, the language-switch label, and language validation all reflect the change without any other edit. Check that all current bilingual behaviour is otherwise unchanged.

**Acceptance Scenarios**:

1. **Given** `LANGUAGE_CODE` is Malayalam, **When** a first-time visitor with no saved choice and no language in the link opens any page, **Then** the page is shown in Malayalam, exactly as it is today.
2. **Given** a maintainer changes `LANGUAGE_CODE` to English, **When** a first-time visitor opens any page or error page, **Then** it is shown in English without any other edit.
3. **Given** a visitor is viewing the site in one of the configured languages, **When** they look at the language switch, **Then** it offers the configured languages other than the current one, each labelled with the display name and accessible label from its settings entry. With the current Malayalam and English configuration, this is exactly one language, so the switch looks and behaves as it does today.
4. **Given** a language code that is not in the configured list, **When** it arrives through a link, a saved choice, or a switch submission, **Then** it is rejected exactly as unsupported languages are rejected today.
5. **Given** the configuration is invalid in any way listed in FR-008 (for example, a `LANGUAGE_CODE` default that is not in the language list, or duplicate codes), **When** the site's settings load in any way (production web server, tests, or management commands), **Then** loading fails with a clear message explaining the problem and pointing to the "how to add a language" guide. **And when** the configuration checks run in CI, **Then** they report the same problem.

---

### User Story 3 - Know how to add a language later (Priority: P3)

A future maintainer planning to add a third interface language, or a second corpus language such as Tamil, finds written guidance. The guidance says which steps are configuration, which are translation and content, and which need a design decision or a constitution amendment.

**Why this priority**: This documentation lowers the cost and risk of future language work. Nothing in the MVP depends on it, so it comes last.

**Independent Test**: A reviewer who did not write the code reads the contributor guide and the architecture document. They can list every step needed to add an interface language and the design rules for a corpus language, without opening the code.

**Acceptance Scenarios**:

1. **Given** the contributor guide, **When** a maintainer reads its "how to add a language" section, **Then** it lists:
   - the single configuration entry to add;
   - how to create and compile the new translation file;
   - the translated page content to supply;
   - the typography check for a new script;
   - the tests to extend;
   - the fact that the language handling already works from the list for any number of languages, but the switch's current two-way design is meant for one alternative language, so offering two or more needs a UX decision (for example, a selector) in its own spec.
2. **Given** the architecture document, **When** a maintainer reads its language design note, **Then** it distinguishes the **interface language** (the language the site's text is shown in) from the **corpus language** (the language volunteers read aloud and that datasets contain). It states that future sentences, recordings, reviews, and dataset exports should carry a corpus-language code. It says the site name and dataset location should come from per-corpus-language configuration, and that adding a corpus language needs a constitution amendment.

---

### Edge Cases

- **Saved or linked language removed from configuration**: A visitor's saved choice or link names a language that is no longer configured. They fall back to the configured default and see no error.
- **Error with no usable language information**: An error page is reached with no language in the link and no saved choice. It is shown entirely in the configured default language.
- **Missing translation**: A display name or message has no translation for the current language. The site shows the configured display name from the language's settings entry and never shows a blank label.
- **Invalid configuration**: Any case listed in FR-008, such as the `LANGUAGE_CODE` default missing from the language list or duplicate codes. The site fails as soon as its settings load, including under the production web server, and the CI configuration checks report the same problem, so it cannot run in a broken state. The number of languages in the list is not restricted.
- **Language-code casing**: A code arrives with unexpected casing. It is treated the same way as today; this change does not add any new normalisation.

## Requirements *(mandatory)*

### Functional Requirements

**Error text (User Story 1)**

- **FR-001**: The language-switch error page MUST show the site name, page title, explanation, and home link entirely in the current page language. It MUST NOT show untranslated or combined-language text such as "Home / മുഖം".
- **FR-002**: Language-switch error explanations MUST NOT name particular languages. They MUST refer to the site's language control in a way that stays correct whatever languages are configured.
- **FR-003**: Every new or changed user-facing string MUST have Malayalam and English translations, and the page MUST keep its correct language markup.

**Single source of language configuration (User Story 2)**

- **FR-004**: The set of supported interface languages MUST be defined in exactly one language list in the site settings. Language validation, link handling, saved-choice handling, and the language switch MUST all read from that one definition.
- **FR-005**: Each interface language MUST have a single configuration entry. The entry holds the language's code, its display name in its own script, and the accessible label used to switch to it.
- **FR-006**: The default language used when no valid choice is available MUST come from the site's `LANGUAGE_CODE` setting. It MUST NOT be written separately anywhere else, including as a hardcoded fallback.
- **FR-007**: The languages offered by the language switch MUST be worked out from the configured list as every configured language except the current one. No hardcoded language codes or two-language assumptions (such as "if English then Malayalam, otherwise English") may be used. The logic MUST keep working if more languages are added to the list.
- **FR-008**: The site MUST fail whenever its settings load (this covers the production web server, tests, and management commands) with a clear, documented error in at least these cases:
  - the language list is empty;
  - an entry has a blank code, display name, or accessible label;
  - the list contains duplicate codes;
  - the `LANGUAGE_CODE` default is not in the configured language list.

  The same problem MUST also be reported through the configuration checks that CI runs, using the same message. The check MUST NOT limit how many languages the list contains.
- **FR-009**: For visitors, behaviour with the current Malayalam and English configuration MUST be unchanged. This covers pages, links, saved choices, redirects, caching headers, and switch labels, apart from the error-page text fixed by FR-001 and FR-002.

**Documentation (User Story 3)**

- **FR-010**: The contributor guide MUST include a "how to add a language" section covering the steps listed in User Story 3, Acceptance Scenario 1.
- **FR-011**: The architecture document MUST include a language design note covering the points in User Story 3, Acceptance Scenario 2. The note MUST say it is guidance, not a binding rule.
- **FR-012**: Every configuration setting introduced or changed by this feature MUST be documented in the relevant project documents in the same change.

### Key Entities

- **Interface language entry**: One supported interface language. Its attributes are:
  - a language code;
  - a display name written in that language's own script;
  - an accessible label for switching to it.

  The MVP configures two entries (Malayalam and English). The list has no fixed size, and one entry is the default.
- **Default interface language**: The language set by `LANGUAGE_CODE` and used when a visitor has no valid language in the link and no valid saved choice.
- **Corpus language** (documented only, not built): The language volunteers read aloud and that a dataset contains. The design note describes it for future phases.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On 100% of language-switch error pages, in both languages and for all three error types, there is zero text in a language other than the page language.
- **SC-002**: Changing the default language (through `LANGUAGE_CODE`), or a language's display name or accessible label, needs an edit in exactly one place, and this is checked by automated tests.
- **SC-003**: With the current configuration, 100% of existing automated checks for public pages, language handling, and licences still pass, with only the expectations for the fixed error-page text changed.
- **SC-004**: Tests confirm that each invalid configuration listed in FR-008 makes loading the settings fail and makes the CI configuration checks fail, each with a message that names the problem.
- **SC-005**: A maintainer who did not write this change can list every step for adding an interface language, and the design rules for a corpus language, from the documentation alone in under 15 minutes.

## Assumptions

- The two-way language switch design stays in place. Its logic works from the list (FR-007), but a visual design for offering two or more alternative languages, for example a selector, is out of scope and needs its own spec and UX approval.
- No new corpus language, data model, or recording feature is built. The corpus-language design note is guidance only. Making it binding needs a constitution amendment under the Governance section.
- Typography for a new script, such as fonts and line height, stays in the shared stylesheet. The "how to add a language" guide documents it rather than adding it to the per-language settings entry. Adding a font still needs the licence check in Principle VI.
- The site name stays "Malayalam Speech Corpus" and is translated through the existing translation files. Making the site name depend on the corpus language is deferred to the design note.
- The existing Docker build already compiles every translation file it finds, so it needs no change.
- No new third-party dependency or asset is added, so `NOTICE.md` does not change.
