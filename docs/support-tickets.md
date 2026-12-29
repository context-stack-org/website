# AI helper for support tickets

Example · Support teams

Also called AMS (application management services).

An AI helper can summarize tickets, spot missing details, suggest the right team, and draft a reply. On its own, it must not close tickets, approve exceptions, change live systems, or send restricted data outside.

> AI suggests. Fixed rules and people check, approve, run, and record.

*Example only, not a product or customer story. Works beside your existing service management.*

## One short story

An AI agent resets Ravi's password. Later, another agent, in another chat, wants to change the phone he uses to confirm it's him (his MFA device). Each step looks normal. Together they could hand over his account.

If you have a rule for this pair, the second step waits. A person looks at it and says yes or no.

**The limit:** these rules cover only the pairs you list. They match users by the name in the request, so two different names for the same person are not connected.

## What can run, and what waits

**AI may:**
- Summarize tickets
- List missing details
- Suggest a category and team
- Find approved articles
- Draft a reply for review

**Never the AI alone:**
- Close tickets
- Change priority
- Approve exceptions
- Make customer promises
- Reply straight to a customer
- Change live systems
- Send restricted data outside

## How one ticket moves

1. **ContextOps:** Every article has an owner and a date to check it again. This is a way of working. It does not block an old article by itself.
2. **ContextBoundary:** Your rules say which ticket fields and tools the AI may use, what needs approval, what is refused, and what may leave.
3. **Sthala:** Helps you decide where the AI should run, based on the data. It is an early alpha.
4. **Gateway:** Applies the ContextBoundary rules to each request and keeps a record. It controls only the requests that go through it.

## What the record looks like

In this example, an agent asked to make a change. The gateway held it until the right person approves. It was made with test keys and an example policy.

If someone changes the record later, the check finds it and says what is wrong.

What the agent asked for

Invoke `apply-change` as `agent:run-l1`

deterministic check

What the gateway decided

**approve** rule R3 · tier_escalation

Held, not executed. Requires `role:run-lead-apac` to approve before anything runs.

Sealed, and checkable by a stranger

**policy** 8ec5c23a…502c7188

**event** 66a14a25…afc4c5a8

**hash_alg** sha-256

Produced locally from the reference gateway's AMS example — ephemeral test keys, example policy. Alter the agent signature, any payload field, the hash chain or the gateway seal and each fails with a different named code. Verify it yourself, from a clean clone of the reference gateway:

`node audit/verify-receipt.mjs examples/ams-ticket-change/receipts/sample-receipt.json --public-keys examples/ams-ticket-change/receipts/sample-public-keys.json` It prints `valid: true`, `code: intact`, `event_count: 3`.

## Questions before you start

- Who owns each help article?
- What happens when a guide expires?
- Which ticket fields can the AI see?
- Which actions need approval?
- Where does ticket data run?
- Is it recorded who approved?

## Next steps

- [Hold-and-approve story](https://context-stack.org/hold-and-approve.html)
- [Find your AI problem](https://context-stack.org/which-ai-problem.html)
- [AI governance guide](https://context-stack.org/ai-governance-framework.html)
- [Repositories](https://context-stack.org/repositories.html)
