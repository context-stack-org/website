# website

Current status: unversioned website source, with no tagged release. Official home: https://github.com/context-stack-org. Latest versions of all parts: https://context-stack.org/llms.txt

Static source for **[context-stack.org](https://context-stack.org/)**, the public front door for the Context Stack projects.

Published with GitHub Pages from `main`. No build step: the files in this repository are the files served.

## What is here

| Path | Serves |
|---|---|
| `index.html` | Landing page and guided assessment |
| `which-ai-problem.html` | Five stories that link to exact framework sections |
| `ai-governance.html` | AI governance concepts reference |
| `ai-governance-framework.html` | Framework guide, including AARM standards alignment |
| `repositories.html` | Repository map |
| `consulting.html` | ContextBoundary consulting enablement entry point |
| `use-case-ams-ticket-agent.html` | Public AMS ticket agent use case |
| `maintainer.html` | Who maintains the project, and the delivery background behind it |
| `mcp/` | MCP access page |
| `llms.txt` | Machine-readable discovery file |
| `sitemap.xml`, `robots.txt` | Crawler directives |
| `assets/` | Shared styles and explainer assets |

Story copy lives in `scripts/ai-problem-stories.json`. After editing it, run `python scripts/build_ai_problem_pages.py` and commit the refreshed HTML.

## Constraints

These statements are load-bearing and appear identically in `llms.txt`, in the page prose, and in the pages' structured data:

- AARM is a Cloud Security Alliance standard, not a Context Stack standard.
- Context Stack is AARM-aligned. No conformance claim is made.
- Not listed on the CSA Builder Registry.
- No independent conformance review has been undertaken.
- Griha is a reference implementation, not a product.

Changes to any of the three surfaces must keep all five wordings byte-identical.

## The projects this site describes

[ContextOps](https://github.com/context-stack-org/ContextOps) · [ContextBoundary](https://github.com/context-stack-org/ContextBoundary) · [contextboundary-gw](https://github.com/context-stack-org/contextboundary-gw) · [Sthala](https://github.com/context-stack-org/Sthala) · [Griha](https://github.com/context-stack-org/Griha) · [context-stack](https://github.com/context-stack-org/context-stack) · [context-stack-mcp](https://github.com/context-stack-org/context-stack-mcp)

## Changelog

- 2026-08-30 — published `consulting.html` as the public ContextBoundary consulting enablement entry point; linked it from homepage resources, primary navigation, footer, `llms.txt`, and `sitemap.xml`.

## Licence

Apache-2.0. See `LICENSE`.
