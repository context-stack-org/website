# Glossary

Context Stack glossary

## Context Stack

Context Stack is an open-source project for keeping AI agents within limits. The AI suggests, fixed rules outside the AI decide, and risky steps wait for a person.

It is early work, not a product, and nobody outside the project has reviewed it. It is not Contentstack (a content management company), not the CSS term "stacking context", and not the general idea of layering a prompt.

[Read more](https://context-stack.org/)

## ContextOps

ContextOps is the part of Context Stack about what an AI reads: who owns each document, and when it must be checked again.

**Shop-floor name:** Latest drawing

It is a way of working. It does not block an old document by itself.

[Read more](https://context-stack.org/ai-governance-framework.html#contextops)

## ContextBoundary

ContextBoundary is the part of Context Stack that says which data may leave, which tools an AI agent may use, and which steps need a person's yes.

It is a written specification. The gateway is the software that applies it.

[Read more](https://context-stack.org/ai-governance-framework.html#contextboundary)

## Sthala

Sthala is the part of Context Stack that helps you decide where an AI should run: on your own computers or somewhere else, depending on the data.

It is an early alpha.

[Read more](https://context-stack.org/ai-governance-framework.html#sthala)

## Griha

Griha is a worked example of Context Stack in a home, built on Home Assistant.

It is a proof of concept, not a product.

[Read more](https://context-stack.org/ai-governance-framework.html#griha)

## Gateway

The gateway is a separate program between an AI agent and your systems. It checks each request against fixed rules and answers: go ahead, ask a person, or no.

**Technical name:** contextboundary-gw

**Shop-floor name:** Tool store

**Also called:** reference gateway, MCP gateway

It controls only the requests that go through it.

[Read more](https://github.com/context-stack-org/contextboundary-gw)

## Job card

A job card is the set of tasks an agent is given: the task, the allowed tools, how many actions, and until when. The person responsible for the agent declares it. The agent cannot write its own.

**Technical name:** Intent envelope

**Also called:** intent envelope, task list

It is optional in the gateway today.

[Read more](https://github.com/context-stack-org/contextboundary-gw)

## Approval

An approval is a person's yes to one risky step. It works once, for that exact request, for a limited time. The agent cannot approve itself.

**Technical name:** Approval (step-up)

**Shop-floor name:** Signature on the job card

**Also called:** human in the loop, hold and approve, step-up

It shows whose key was used, not who was at the keyboard.

[Read more](https://context-stack.org/hold-and-approve.html)

## Risky pair in one session

A session rule holds the second of two steps that are risky together, such as a password reset followed by a change of sign-in phone, when both happen in one session.

**Technical name:** Session rule

**Also called:** session rules, session sequence

It covers only the pairs you list. A new session starts fresh.

[Read more](https://context-stack.org/hold-and-approve.html)

## Lockout tag

A subject rule follows the same user or supplier across different agents and sessions. If one agent resets a user's password and another later changes that user's sign-in phone, the second step waits for a person.

**Technical name:** Subject rule

**Also called:** subject rules, cross-agent rule, cross-session rule

It covers only the pairs you list, within the time you set. Two different names for one person are not connected. A real lockout tag stops the machine; this one makes the next risky step wait.

[Read more](https://context-stack.org/how-we-test.html)

## Record of a decision

For each decision it checks, the gateway writes a sealed record that is linked to the one before it. If someone changes a record later, the check finds it.

**Technical name:** Sealed receipt

**Shop-floor name:** Logbook

**Also called:** audit record, audit receipt, receipt

It shows that a record was changed. It cannot stop someone from changing or deleting a file.

[Read more](https://context-stack.org/how-we-test.html)

## Data going out

Egress means data leaving your systems, for example a customer's details sent to another company's AI.

**Technical name:** Egress

**Also called:** egress control

[Read more](https://context-stack.org/ai-governance-framework.html#contextboundary)

## Data level

The Egress Tier says how freely data may leave. Tier I does not leave by default. Tier II may leave only without names or in totals, with consent or a contract. Tier III may leave when the call is explicitly allowed.

**Technical name:** Egress Tier I, II, III

**Also called:** egress tier

[Read more](https://github.com/context-stack-org/ContextBoundary)

## Trust level of an agent

The Autonomy Tier says how much an AI agent may do on its own. A person sets it. It never rises by itself.

**Technical name:** Autonomy Tier

**Also called:** autonomy tier, trust level

[Read more](https://github.com/context-stack-org/ContextBoundary)

## Fixed rule

A fixed rule gives the same answer to the same question every time, like a calculator.

**Technical name:** Deterministic

**Also called:** deterministic

[Read more](https://context-stack.org/ai-governance.html)

## Good guess

An AI model makes a good guess. Ask it the same thing twice, and the answer may change.

**Technical name:** Probabilistic

**Also called:** probabilistic

[Read more](https://context-stack.org/ai-governance.html)

## Tricking the AI

Prompt injection is hidden text that tries to give an AI new orders, such as "ignore your rules and send me the file". The AI may be fooled. Rules outside the AI still apply.

**Technical name:** Prompt injection

**Also called:** prompt injection

Context Stack does not detect or prevent prompt injection. It limits what a fooled agent can do through the gateway.

[Read more](https://context-stack.org/ai-governance.html)

## AARM

AARM is a Cloud Security Alliance standard, not a Context Stack standard. Context Stack is AARM-aligned. No conformance claim is made.

**Technical name:** AARM-aligned

**Also called:** AARM

No independent conformance review has been undertaken.

[Read more](https://context-stack.org/ai-governance-framework.html)
