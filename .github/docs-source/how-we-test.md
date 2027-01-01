# How we test

## A good kitchen gets inspected. So do we.

Context Stack puts a gateway between an AI agent and your systems. Every request the agent sends through it gets one answer: go ahead, ask a person, or no. Our tests try to make it give the wrong answer.

## What we believe

1. **Test what must never happen.** It is easy to show that good requests pass. The real question is whether a bad one can.
2. **Assume the AI can be fooled.** Of the 131 scenarios, 25 are marked as attacks: false claims, fake approvals, guessed tool names, hidden passwords.
3. **A second pair of eyes, always.** One AI builds. Another checks the work. A person approves every release.
4. **Test the tests.** We switch off a safety check and see if the tests notice. A test that cannot fail proves nothing.
5. **Test cases we didn't plan.** A program sends random requests all night. A second version of the rules, written separately, must agree on what to stop.
6. **You're welcome to try it.** Every test comes with the command to run it.

## New in gateway v2.6.0

All 131 scenarios still pass. New tests check three more things: a person can approve one single step, an agent can only act on the accounts or addresses on its job card, and the first use of a new address waits for a person.

[Run the tests yourself](/docs/run-the-tests)

## The numbers, for gateway v2.5.0

| What | Result |
|---|---|
| Written tests | 131 of 131 pass |
| Safety checks removed on purpose | 18 of 18 noticed by the tests |
| Random sequences of requests overnight | 200,048 tried, 0 wrongly let through |

## All 131 tests, in plain words

| Group | Tests | Example |
|---|---:|---|
| Who is asking | 6 | A request arrives with no identity |
| Which tools it can see | 5 | An agent guesses the name of a hidden tool |
| What it may do | 11 | The request claims a higher trust level |
| What data may leave | 21 | A password is hidden inside ordinary data |
| When a system is down | 6 | A fake message names a weaker backup |
| Ways around the check | 5 | Several requests are packed into one |
| Can the record be trusted | 11 | Someone changes a record afterwards |
| Risky pairs in one session | 18 | Reset a password, then change the MFA device |
| When a person approves | 18 | The agent changes one detail after the approval |
| Risky pairs across agents and sessions | 30 | One agent changes a supplier's bank details, another pays |

**[Download all 131 tests (CSV)](https://github.com/context-stack-org/contextboundary-gw/raw/refs/heads/main/test/TEST-CASES.csv)** · **[Run them yourself](https://github.com/context-stack-org/contextboundary-gw#quickstart)**

## What this does not prove

- That nothing can go wrong. Tests show what we tried, not everything that exists.
- That the AI gives good answers. We test the gateway, not the model.
- Anything about requests that do not go through the gateway.
- We wrote these tests ourselves. You can run every one of them.
