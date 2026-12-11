---
id: testing
title: Testing
tier: 2
applyTo: "**/{test,tests,spec,__tests__}/**, **/*{_test,.test,.spec,Test,Tests}.*"
skills: []
owner: repo-owner
---

## Non-negotiable

1. A bug fix ships with a test that fails before the fix and passes after.
   *Why:* without it you have no evidence the fix addresses the reported defect rather
   than a similar-looking one.

2. Tests are deterministic. No wall-clock dependence, no unseeded randomness, no
   network, no reliance on test execution order.
   *Check:* the suite passes with `-p no:randomly` disabled — i.e. under shuffled order.

3. Time is injected, never read from the system in code under test. `IClock`,
   `freezegun`, `tokio::time::pause`, `FakeTimeProvider`.
   *Why:* wall-clock tests fail at midnight, at year boundaries, and in other time zones
   — and they fail on someone else's machine, at which point they get deleted.

4. A test that is flaky is either fixed or deleted, within one week. Never retried into
   green.
   *Why:* a retried flaky test trains the team to ignore red, which is the only signal
   the suite produces.

5. Assert on behavior and observable output, not on internal call sequences.
   *Why:* mock-interaction assertions fail on every refactor and pass through real
   regressions — the exact inverse of what a test should do.

## Prefer

6. The proportions that actually pay: many fast unit tests, a meaningful layer of
   integration tests against real dependencies (Testcontainers), few end-to-end tests.

7. Real dependencies in a container over mocks for anything with meaningful semantics —
   databases, brokers, caches. A mocked Kafka consumer proves nothing about rebalancing,
   offset commits, or ordering.

8. Property-based tests for anything with an algebraic invariant: serializers
   (round-trip), parsers, numeric routines, ordering, idempotency.
   Hypothesis (Python), proptest/quickcheck (Rust), fast-check (TS), FsCheck (.NET).

9. Golden/approval tests for complex output structures, with the diff reviewed on
   change rather than blindly re-baselined.

10. Test names that state the proposition:
    `settle_rejects_when_ledger_balance_would_go_negative`, not `test_settle_2`.

11. Fixtures built by factory functions with sensible defaults and per-test overrides.
    Shared mutable fixture state is a source of order-dependence.

12. Coverage as a diagnostic to find untested branches, never as a target. Coverage
    percentage is trivially gamed and correlates weakly with defect detection.

## Avoid

13. Tests that reimplement the logic they are testing. If the test computes the expected
    value with the same algorithm, it asserts only that the code is self-consistent.

14. Sleeps for synchronization. Poll a condition with a timeout, or use the framework's
    synchronization primitive.

15. One test asserting ten unrelated things. When it fails you learn one bit of
    information instead of ten.

16. Snapshot tests over volatile output (timestamps, ordering, generated ids) without
    normalization.

17. Skipping or commenting out a failing test to unblock a merge. Fix it, or delete it
    and record the loss of coverage in the PR.
