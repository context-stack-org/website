# website

Current status: unversioned website source, with no tagged release. Official home: https://github.com/context-stack-org. Latest versions of all parts: https://context-stack.org/llms.txt

Static source for **[context-stack.org](https://context-stack.org/)**, the public front door for the Context Stack projects.

The host serves the checked-in files. Run the generators locally when you change their sources.

## What is here

| Public address | Serves |
|---|---|
| `/` | Landing page and guided assessment |
| `/which-ai-problem` | Five stories that link to framework sections |
| `/ai-governance-framework` | Framework guide, including AARM standards alignment |
| `/repositories` | Repository map |
| `/hold-and-approve` | Interactive example of a step held for approval |
| `/maintainer` | Project maintainer |
| `/mcp/` | MCP access |
| `/docs/` | Documentation index |
| `/docs/what-is-context-stack` | Project overview |
| `/docs/every-team` | Rules across agents and teams |
| `/docs/plan-a-trial` | Safe trial plan |
| `/docs/questions` | Questions teams ask first |
| `/docs/contextual-governance` | AI contextual governance |
| `/docs/concepts` | Governance concepts |
| `/docs/glossary` | Glossary |
| `/docs/support-tickets` | IT support ticket example |
| `/docs/run-the-tests` | Local test instructions |
| `/docs/connect-ai` | Assistant setup |
| `/docs/how-we-test` | Test coverage |
| `/docs/known-limits` | Known limits |
| `/llms.txt`, `/llms-full.txt` | Assistant discovery and full docs text |
| `/.well-known/ai-catalog.json`, `/.well-known/ard.json` | MCP server and skill catalog |
| `/sitemap.xml`, `/robots.txt` | Crawler directives |
| `/assets/` | Shared styles and explainer assets |

Docs sources live in `.github/docs-source/`. Install the build dependencies with `python -m pip install -r scripts/docs-requirements.txt` and run `python scripts/build_docs.py` after editing those sources. After editing the stories in `scripts/ai-problem-stories.json`, run `python scripts/build_ai_problem_pages.py`.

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
