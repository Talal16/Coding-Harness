# Engineering review

Keep the smallest change that satisfies an observable acceptance test. Preserve public contracts or document migration and rollback. Follow the existing build, formatter and naming conventions.

## SOLID review questions

- Single responsibility. Can policy change independently of persistence and HTTP formatting?
- Open/closed. Where a second implementation exists, can it be added without editing unrelated policy branches?
- Liskov substitution. Run the same contract tests for each implementation, including failure semantics.
- Interface segregation. Does a read-only consumer depend on write operations? Narrow the contract.
- Dependency inversion. Let the use case own the interface it needs. Inject external services at composition time.

## Clean architecture and clean code

Keep dependencies pointing toward business rules. Map transport DTOs and ORM models at boundaries. Keep transactions explicit. Avoid adding layers to trivial code without a concrete benefit. Name functions for behavior, isolate side effects, remove dead branches and explain surprising constraints in comments.

For an order cancellation, the controller authenticates and maps input. The use case checks ownership and state. A repository adapter persists atomically. Test duplicate requests and failed writes. In Spring Boot, isolate JPA in the adapter and test transaction rollback. In FastAPI, inject the adapter via Depends at the route boundary and test with an override.

## Release evidence

Reproduce bugs before fixing when possible. Show the failing assertion and passing result. Run affected unit, contract and integration suites plus project lint/build. Check migrations on disposable data. Review diff for unrelated churn and weakened tests. If a command fails twice for the same reason, isolate a smaller reproduction before retrying. Never label skipped checks passed.
