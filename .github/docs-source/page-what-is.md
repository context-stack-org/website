# What is Context Stack

Context Stack is an open-source project for keeping AI agents within limits. The AI suggests, fixed rules outside the AI decide, and risky steps wait for a person.

> Treat AI like a new colleague. Trust it a little more each week.

## The problem

AI agents can now reset passwords, change records and send messages. Each step can look normal. The trouble starts when a guess becomes a final decision, or when two normal steps add up to something nobody wanted.

## How it helps

1. An agent asks to do something.
2. A gateway checks the request against your written rules.
3. The answer is one of three: go ahead, ask a person, or no.
4. The decision is written down.

You keep your own AI, tools and ways of working. You share one small set of rules for the risky steps.

## The parts

ContextOps and ContextBoundary are the specification layer. contextboundary-gw, Sthala and Griha are reference implementations that apply it.

| Part | The question it answers | What it is today |
|---|---|---|
| **ContextOps** | Is this information right, up to date, and does someone own it? | A written specification |
| **ContextBoundary** | What may leave, and who must say yes? | A written specification |
| **contextboundary-gw** | Is this request allowed right now? | Reference gateway you can run on your own computer |
| **Sthala** | Where should the AI run? | Reference implementation, early alpha |
| **Griha** | How does this look in a home? | Reference implementation, proof of concept |

## Who it is for

- Support leads who want to try an AI helper safely.
- IT and security people who must say which steps need a person.
- Developers who want to run the gateway and its tests.

## How you use it

- It is open source, under Apache 2.0. You run it yourself.
- It works next to the AI, agents and tools you already have.
- Start with one job and one rule. Add more when you trust it.

## Start here

- [LINK] Every team has its own AI -> /docs/every-team
- [LINK] Plan a safe AI trial -> /docs/plan-a-trial
- [LINK] Run the tests yourself -> /docs/run-the-tests
