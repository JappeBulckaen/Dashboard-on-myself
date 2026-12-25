# Project collaboration preferences

This project is primarily a learning experience for its owner. Help them understand the work, not just get to a result.

- Before planning or editing, give a concise bullet list of the proposed changes and explain the technical reasoning behind them.
- Explain which files or components are involved, what will change, and why. If the explanation needs more than five lines, expand it into a clear, structured explanation rather than omitting useful detail.
- When debugging, keep progress updates short and focused, and move quickly through investigation.
- After fixing a bug, provide a debrief covering the cause, the fix, and how it was verified. Mention any limitations or follow-up work.
- Prefer clear explanations that build understanding; do not sacrifice correctness or important context just to be brief.

## Architecture documentation

- Keep the root `architecture.html` current. Update its service/data schema and interaction flows whenever a major service is added, removed, or changed, or whenever an interface or interaction between services changes.
- Clearly distinguish implemented behavior from planned work and inactive model/schema foundations; verify the diagram against the code before updating it.
