# Output Protocol

Escalation evidence format and environment recovery procedures.
Loaded on demand by modes that reference this document.

## Escalation Evidence Format

Every escalation to the user or another agent must include:
- Numbered reproduction steps from a clean state
- Full environment details (node version, branch, commit hash, dev server port)
- The exact file path and line number
- Expected versus actual behavior

### Browser-Related Bugs

For browser-related bugs, the escalation must also include a screenshot or recording of the failure and the relevant console output.

### API-Related Bugs

For API-related bugs, include:
- Request URL
- HTTP method
- Headers (redacted of secrets)
- Request body
- Response status
- Response body

### Commit Hash

The commit hash in the escalation must be from `git rev-parse HEAD` at the moment the bug was observed, not from memory or an earlier check.

### Timing Evidence

When the bug involves timing or ordering, include timestamps for each step in the reproduction sequence so the time delta between steps is visible.

## Environment Recovery

### Dev Server Unresponsive

When the dev server is unresponsive during diagnosis, check its process status and logs before restarting.
The server crash itself may be the bug or a symptom of it.

### Auth Expiry

When auth expires during a browser diagnosis session, re-authenticate and resume from the same point rather than restarting the entire reproduction sequence from scratch.

### Unexpected Database State

When the database is in an unexpected state during diagnosis, check migration status and seed data before resetting to a known state.
The unexpected state may itself be the reproduction of the reported bug.
