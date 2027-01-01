[EYEBROW] For support leads

# Every team has its own AI. Who hangs the tag on the machine?

In a factory, a worker who repairs a machine hangs a tag on it. The next shift sees the tag, even if the two teams never speak. **The tag hangs on the machine, not on the worker.**

AI agents in most companies have no such tag.

## What can go wrong

- **Team A's agent** resets Ravi's password. Its rules allow that.
- **Team B's agent** changes the phone Ravi uses to sign in. Its rules allow that too.

Both teams did their job. Together, the two steps could hand over Ravi's account. Nobody saw both.

## What we do about it

Keep your teams, tools and ways of working. Share one small set of rules for the risky steps.

1. **Job card.** You can give each agent a list: this task, these tools, this many actions, until this time. The agent can't write its own card.
2. **Tool store.** The agent asks for a tool. A gateway checks the rules before it hands the tool over.
3. **Tag.** The first risky step leaves a tag on Ravi's account. The next one, from any team, waits.
4. **Signature.** A person looks and says yes or no. The yes is for this one step, once.
5. **Logbook.** Each decision is written down. If someone changes the record later, the check finds it.

## Can the gateway do this today?

Yes, since version 2.5.0. The open-source gateway can connect two steps on the same account across different AI agents, teams and sessions. The second step waits until a person approves that exact request. The technical name is a **subject rule**.

[BUTTON] See a step being held -> https://context-stack.org/hold-and-approve

The demo shows one session only.

## How it works in practice

- A real tag stops the machine. Ours makes the next risky step wait for a person.
- It works only for the pairs you list, and only within the time you set.
- Both agents must go through the gateway and use the same user ID for Ravi.

## Try it

- [LINK] How we test, in plain words -> https://context-stack.org/docs/how-we-test
- [LINK] AI helper for support tickets -> https://context-stack.org/docs/support-tickets
- [LINK] The gateway -> https://github.com/context-stack-org/contextboundary-gw

**One question for you:** which two steps in your work should never happen without a person looking? [LINK] Tell us -> https://github.com/context-stack-org/ContextBoundary/issues
