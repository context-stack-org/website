# Known limits

Every tool has limits. Here are ours in one place, so you can plan your trial around them.

## What it can and cannot see

- It checks only the requests that go through it. An agent that reaches a system another way is not checked.
- It does not judge if the AI's answer is good.
- It does not detect prompt injection. It limits what a fooled agent can do through the gateway.
- It refuses MCP resources and prompts. It does not check them yet.
- It refuses streamed answers from a tool, because it cannot check them yet.

## Rules for risky pairs

- They cover only the pairs you list, within the time you set.
- Every tool must use the same name for the same person or supplier.
- They work inside one gateway setup.

## Approvals and records

- An approval shows whose key was used, not who was at the keyboard.
- On one laptop, one person can hold every key.
- A changed record can be detected. Nothing stops someone from deleting a file.

## How ready it is

- You run it yourself. It is not a hosted service.
- Using it for real work needs your own keys, settings and security review.
- We wrote the tests ourselves. No outside company has tested the gateway.
- Sthala is an early alpha. Griha is a proof of concept.
- The trial templates are new. They have not been used in a client engagement yet.

## Claim limits

- AARM is a Cloud Security Alliance standard, not a Context Stack standard.
- Context Stack is AARM-aligned. No conformance claim is made.
- Not listed on the CSA Builder Registry.
- No independent conformance review has been undertaken.
- Griha is a reference implementation, not a product.

## Found another one?

- [Tell us](https://github.com/context-stack-org/contextboundary-gw/issues)
- [Report a security problem privately](https://github.com/context-stack-org/contextboundary-gw/security)
