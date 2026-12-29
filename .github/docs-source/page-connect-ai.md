# Connect your AI assistant

You can let your own AI assistant read Context Stack directly. It can look things up. It cannot change anything.

Do not send customer data or company secrets. The questions you ask still go to your AI provider and to this server.

## The quickest way

Give your assistant this address and ask your question:

```
https://context-stack.org/llms.txt
```

It is a short list of our pages, written for AI. If your assistant can read one large file, use `https://context-stack.org/llms-full.txt`.

## Connect it for good

Our server uses MCP, a common way for AI assistants to reach outside tools. There is no sign-in and no key.

```
https://mcp.context-stack.org/mcp
```

**Claude and ChatGPT:** add it as a custom connector in settings, if your plan and your company allow it. Paste the address above.

**Claude Code:**

```
claude mcp add --transport http context-stack https://mcp.context-stack.org/mcp
```

**VS Code**, in `.vscode/mcp.json`:

```
{
  "servers": {
    "context-stack": { "type": "http", "url": "https://mcp.context-stack.org/mcp" }
  }
}
```

**Cursor**, in `.cursor/mcp.json`:

```
{
  "mcpServers": {
    "context-stack": { "url": "https://mcp.context-stack.org/mcp" }
  }
}
```

## Try these questions

- What is a subject rule, in plain words?
- Which part of Context Stack fits a support team?
- What does Context Stack not do?

## On every docs page

- **Copy page** copies the page as plain text for your AI.
- **View as text** opens the same page without design.
- Add `.md` to a docs address to get the same text.

## Good to know

- This server explains Context Stack. It does not control your agents. That is the gateway's job, and you run the gateway yourself.
- An AI assistant can still get things wrong. Check important answers on the page itself.
