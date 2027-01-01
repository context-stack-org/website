# Questions teams ask first

## Where does the approver say yes?

In a small program on the approver's own computer. It shows the exact step and asks for yes or no. There is no message by mail or Teams.

## Can a person approve a single step?

Yes, since version 2.6.0. You can mark a tool so that a person is asked every time, for example before a sign-in phone is changed. You can also ask only when an address or account is new.

## What if the approver is away?

Then the step is not done. It stays held and ends with its session. No answer never counts as a yes.

## Does it connect to ServiceNow or Jira?

There is no ready-made connector. The gateway sits in front of tools that use MCP, a common way to connect AI to other systems. If your ticket system, or any other system, offers MCP tools, their requests can go through the gateway.

## What does it cost, and who helps?

It is free and open source (Apache 2.0). You run it yourself. Questions are welcome on [GitHub](https://github.com/context-stack-org/contextboundary-gw/issues).

## How do we make sure no agent goes around it?

Give the agent no other way in. It should not hold a password or key for your systems. The gateway can only check what goes through it.

## Can a step be undone?

Not by the gateway. So decide first which steps are hard to undo, and let those wait for a person or keep them off the job card.

## Does it follow a standard?

AARM (Autonomous Action Runtime Management) is a Cloud Security Alliance standard, not a Context Stack standard. Context Stack is AARM-aligned. No conformance claim is made.
