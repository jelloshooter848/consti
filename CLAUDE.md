# Working notes for Claude

## Working style

- **Delegate long or bulky work to subagents.** Use the Agent tool for long tasks and for
  anything that would fill the main context with material not needed afterward: reading
  long transcripts or reference documents, fact-checking across many files, running
  simulations, and bulk edits. Give the agent a clear, narrow brief and keep only its
  conclusions in the main conversation.
- Decisions belong to the user. Record proposals in `ideas/` with status marks, and mark
  something decided only when the user says so.
