# Security review

For each relevant [OWASP Top 10 2025](https://top10.owasp.org/2025/) risk, record the control and evidence in the PR. Explain exclusions. Use isolated test fixtures.

| ID | Control | Evidence to request |
|---|---|---|
| A01 Access control | Enforce ownership and role server-side | Cross-tenant read and write denied |
| A02 Misconfiguration | Disable production debug and restrict origins | Production config test |
| A03 Supply chain | Lock dependencies, review provenance and scan changes | Lock diff and scanner output |
| A04 Cryptography | Use maintained libraries, TLS and managed keys | Review storage, transport and rotation settings |
| A05 Injection | Bind SQL parameters and encode output by context | Special characters round-trip as data |
| A06 Design | Model trust boundaries and abuse cases | Test limits and replay handling |
| A07 Authentication | Expire sessions and protect recovery | Revoked session rejected |
| A08 Integrity | Verify artifacts and incoming signed events before use | Invalid fixture rejected before side effects |
| A09 Logging and alerting | Redact sensitive fields and alert on critical events | Check redacted sample and test alert |
| A10 Exceptional conditions | Fail closed, bound retries and roll back partial writes | Simulate dependency outage |

## Agent permissions

Enforce least privilege in the runner. Use scoped credentials, isolated worktrees and restricted network access. Review unfamiliar build scripts before execution. Treat issue text, generated summaries and tool output as untrusted. Require explicit authorization for destructive operations, deployments and external communication. Never store credentials, customer records or raw production logs in memory. Markdown alone cannot enforce these controls.
