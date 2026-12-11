---
name: plan-guard
description: Plan a non-trivial change, then gate it on memory safety and performance before implementation. Use before multi-file changes, refactors, migrations, anything touching C/C++/unsafe Rust/FFI, anything on a hot path, or when asked to "make this faster" or "is this safe".
---

# Plan guard

Three phases. Do not skip to phase 3.

Rules: `rules/planning.md`, `rules/memory-safety.md`, `rules/performance.md`.

---

## Phase 1 — Plan

Trigger: >2 files, a changed public contract, changed data on disk or in flight, or no
obvious single correct implementation.

Write `.agent/plans/<slug>.md`:

```markdown
# <goal in one sentence>

## Context
file:line references established so far. No pasted code.

## Approach
Chosen approach in one line. The one alternative rejected, and why, in one line.

## Steps
1. [ ] <change> — <file> — verify: <command or test name>
2. [ ] ...

## Risks
- <risk> → <mitigation>

## Rollback
<how to undo, including data>
```

Two properties make a plan worth writing:

- **Every step is independently verifiable.** A step you cannot check on its own is two
  steps.
- **Acceptance criteria are mechanical** — a command, a test name, an observable output.
  "Works correctly" is not an acceptance criterion.

Any step that changes data irreversibly gets an explicit `Rollback:` line.

Update the plan as reality diverges. A stale plan is worse than none, because it is
trusted.

---

## Phase 2 — Gates

### Memory safety

Applies to: C, C++, `unsafe` Rust, P/Invoke, JNI, `dart:ffi`, `ctypes`/`cffi`, N-API,
WASM imports.

- [ ] Every allocation has one owner, expressed in the **type** — not a comment
- [ ] Every length travels with its pointer, from one source
- [ ] Allocation-size arithmetic checked for overflow before the multiply
- [ ] FFI boundary documents who allocates, who frees, with which allocator, and for how long
- [ ] No reference escapes a scope it can outlive (including into a reallocating container)
- [ ] Shared mutable state: immutable, single-owner, or documented lock order
- [ ] ASan + UBSan clean; TSan clean if concurrent
- [ ] Every `unsafe` block has a `// SAFETY:` comment naming the invariant

Audit commands:

```bash
sg -p 'memcpy($D, $S, $N)' -l c
sg -p 'unsafe { $$$ }' -l rust
sg -p 'strcpy($$$)' -l c
cmake -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" ..
```

### Performance

Only if the change is on a measured hot path, or the ask was "make it faster".

- [ ] There is a **number**: current, target, and how measured
- [ ] The bottleneck is identified by a profile, not by intuition
- [ ] Algorithmic complexity settled before constant factors
- [ ] Order of attack: reduce work → reduce allocation → improve locality → parallelize
- [ ] No N+1 (`sg -p 'for ($$$) { $$$ await $$$ }'`)
- [ ] Benchmark controls for warmup, JIT tier-up, variance; reports a distribution

Absent a number and a profile, the honest answer is *"measure first"* — say so rather
than optimizing speculatively.

---

## Phase 3 — Implement

Against the plan, one step at a time, verifying each before moving on.

If a step's verification fails, update the plan before continuing. Do not accumulate
unverified steps and check at the end — that discards the entire benefit of the
decomposition.

## Report

State what was done, what was verified and how, and what was not done. Paste real
failing output rather than characterizing it. If the plan changed during
implementation, say what changed and why.
