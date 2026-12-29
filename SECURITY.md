# Security policy

## Supported development

This repository is in the public-information MVP stage. Security reports for the website, container configuration, CI, dependency lock, translation handling, and future contribution flows are welcome.

Do not open a public issue with a vulnerability, exploit, access token, contributor data, recording, or reproduction details that could expose a live system.

## Private reporting

If private security reporting is enabled for the hosted repository, use GitHub's **Private vulnerability reporting** flow on the repository's Security tab.

Until the maintainers publish a verified dedicated security contact, do not send sensitive evidence to an address copied from an unverified page or commit. The README and FAQ use a deletion contact for privacy requests, not as an automatic substitute for a security-reporting channel.

Include, when safe:

- affected path or release;
- expected and actual behavior;
- a minimal reproduction;
- impact and threat assumptions;
- relevant dates and logs with personal data redacted; and
- any known workaround.

Maintainers should acknowledge a report, preserve evidence, contain impact, rotate affected credentials, investigate, recover from a trusted image and backup, notify affected people when required, and record the incident. See [operations](docs/operations.md).

## Scope in this slice

The public site accepts no recording or account data. Its language-save action accepts a page key and language only; it is CSRF protected and rejects arbitrary redirect destinations. The app and database must not be directly exposed on the public host, and Caddy is the intended public edge.
