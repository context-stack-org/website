# How we test

## A good kitchen gets inspected. So do we.

Context Stack puts a gateway between an AI agent and your systems. Every request the agent sends through it gets one answer: go ahead, ask a person, or no. Our tests try to make it give the wrong answer.

## What we believe

1. **Test what must never happen.** It is easy to show that good requests pass. The real question is whether a bad one can.
2. **Assume the AI can be fooled.** Of the 131 scenarios from earlier tests, 25 are marked as attacks: false claims, fake approvals, guessed tool names, hidden passwords.
3. **A second pair of eyes, always.** One AI builds. Another checks the work. A person approves every release.
4. **Test the tests.** We switch off a safety check and see if the tests notice. A test that cannot fail proves nothing.
5. **Test cases we didn't plan.** A program sends random requests all night. A second version of the rules, written separately, must agree on what to stop.
6. **You're welcome to try it.** Every test comes with the command to run it.

## Gateway v2.6.0, released 1 Jan 2027

The release lists 131 scenarios from earlier tests of the gateway rules. The table gives separate counts for some current test commands. A scenario is a situation the test runs through. An assertion checks one expected result.

| Suite | Coverage | Local execution |
| --- | --- | --- |
| `test:conformance` | 65 scenarios for the core rules and 18 optional scenarios for sequences of actions in one session | Two separate gateways on your computer |
| `test:session-rules` | Runs the scenarios for sequences of actions in one session on their own | Gateway on your computer |
| `test:step-approvals` | Checks approval of individual steps, who or what a job card allows, which targets the gateway remembers, what the approver sees, and how decisions are recorded and checked later | Local gateway and a stand-in tool server that records what it receives |
| `test:interception` | 93 assertions check which tools an agent can see, how calls and their replies are checked, and whether unsupported requests are blocked | Local gateway and a stand-in tool server that records what it receives |
| `test:receipts` | 10 assertions check that decision records link in order and can be verified with public keys | Node.js |
| `test:intent-envelope` | 28 assertions check that the written limits for a job stay fixed once the job starts | Gateway on your computer |
| `test:r4` | Checks when a result is changed or a step is held until it can proceed, and whether the gateway keeps count of the actions allowed for the job | Local gateway and a stand-in tool server that records what it receives |
| `test:r6` | 17 assertions check signed requests, key changes, repeated requests and verification with public keys | Gateway on your computer |
| `test:r8` | 10 assertions check that OpenTelemetry sends monitoring data | Node.js with a local program that collects the data |
| `test:server-discover` | 15 assertions check that the gateway answers discovery requests itself and uses the rules to decide what to show | Local gateway and a stand-in tool server that records what it receives |

[Run the tests yourself](/docs/run-the-tests) · [Release README](https://github.com/context-stack-org/contextboundary-gw/tree/v2.6.0#quickstart)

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
