# Changelog

- Added How we test and aligned the site's wording across pages.

- Removed the error ledger page. Security issues stay recorded in the gateway's SECURITY.md.

## 2026-12-27

- Replaced the home-page assessment with five problem links and added an interactive guide to their framework sections.
- Added the interactive hold-and-approve story to the home page and the full explainer with a downloadable flow diagram.
- Updated the gateway proof card to v2.4.0 and added the ContextBoundary 1.3.0 release note.

## 2026-12-05

- Core 1.0.0 news item.
- Gateway v2.1.0 news item; error ledger #43 (the router forwarded what it did not govern) and #44 (the fix brief left raw-byte and non-POST paths open); heading updated to forty-four.
- Error ledger #42 (a gate that specified `npm ci` for a repository with no lockfile); heading updated to forty-two.

## 2026-12-04

- Added the ContextBoundary 1.0.0 release news item. The claim ceiling is unchanged.

## 2026-12-03

- Updated the live scenario counts on the homepage and consulting page to 60 green at gateway v2.0.0; dated news remains unchanged.
- Extended the error ledger with #39–#41 and updated its heading to forty-one.
- Added the v2.0.0 release and G3 conformance-clause news item without changing the claim ceiling.

## 2026-08-31

- Added the five standards constraint statements to `consulting.html`, matching `index.html` and `ai-governance.html`.
- Pointed the consulting page at `ContextBoundary/consulting/README.md` as the canonical source for those statements.
- Fixed literal backticks around `contextboundary-gw` in the claim-limits panel.
- Added Content Signals to `robots.txt`: `ai-train=yes, search=yes, ai-input=yes`. All three granted, nothing reserved.
- Kept `robots.txt` in the repository rather than enabling Cloudflare-managed robots.txt, so the file stays under version control.

## 2026-08-30

- Published `consulting.html` as the public ContextBoundary consulting enablement entry point.
- Linked consulting from homepage resources, primary navigation, footer, `llms.txt`, and `sitemap.xml`.
- Published the ContextBoundary consulting package to `ContextBoundary/main` before linking to it from the website.
