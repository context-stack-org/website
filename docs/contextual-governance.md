# What is AI contextual governance?

AI contextual governance means that the rules for an AI depend on the situation: who asks, for which job, and with which data. The same action can be right in one job and wrong in another.

## An example

A hospital's AI agent may open a patient's record to prepare a visit. The same agent has no reason to open that record while it orders supplies. The action is the same. The situation is not.

## What makes up the situation

- **Who:** which agent asks, and which person is responsible for it.
- **Job:** what the agent was asked to do, and until when.
- **Data:** what it reads, and where that may go.
- **History:** what happened just before. A payment looks different when the supplier's bank account was changed an hour ago.

## How Context Stack does it

- A **job card** lists the tools an agent may use for one job and, if you want, the accounts or addresses it may touch. The responsible person writes it. The agent cannot.
- **Rules for risky pairs** notice when two steps are fine alone but risky together. The second one waits for a person.
- **Data levels** say what may leave your organisation.
- The **gateway** checks each request against these rules and keeps a record.

The rules are fixed and written by people. No AI decides if a step is allowed.

## What it does not do

The gateway compares a request with your rules. It does not understand the text of a letter or a ticket, and it does not judge if an answer is good. See [Known limits](/docs/known-limits).

## Next

- [See a step being held](/hold-and-approve)
- [Plan a safe AI trial](/docs/plan-a-trial)
