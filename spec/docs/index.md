# unicaptcha knowledge base

This directory is the design knowledge base for the unicaptcha project. It records
what the project is and how it is designed.

## Documents

| Document | Purpose |
|---|---|
| [goals.md](goals.md) | Motivation, goals, non-goals, target users, v1 scope |
| [architecture.md](architecture.md) | Complete technical design: components, models, flows, defaults, toolchain |
| [bootstrap.md](bootstrap.md) | Local environment setup: uv, venv, dev-loop commands |
| [testing.md](testing.md) | How to run tests and checks |
| [releasing.md](releasing.md) | How to cut a release: consistency rule, PyPI setup, per-release steps |
| [plan.md](plan.md) | Open tasks and parked work (includes formerly deferred items) |
| [competitors.md](competitors.md) | Competitor survey: Go and Python universal libraries (2026-08-24) |
| [providers.md](providers.md) | Supported provider directory: websites and official Python repos |
| [fidelity.md](fidelity.md) | Provider wire-contract verification: algorithm, evidence sources, verification matrix |

## Conventions

- Non-obvious settled constraints are recorded as current rules in the
  affected topical document.
- The project is experimental: pre-1.0, no public API stability obligations. The
  public/internal boundary communicates intent, not commitment.
- Every task that changes user-facing behavior (API surface, kinds, providers,
  errors, config, defaults, semantics, user-facing docs) adds an entry under
  `CHANGELOG.md` `[Unreleased]`; purely internal tasks (tests, refactors,
  internals, spec-only docs) skip it with a one-line note in their report.
