## Report on task: Remove ADR tracking

### Done

- Removed `spec/docs/ADR/` (79 ADR files) and the ADR index, directory
  section, and ADR-specific conventions from `spec/docs/index.md`.
- Added the current rule-recording convention to `spec/docs/index.md`:
  "Non-obvious settled constraints are recorded as current rules in the
  affected topical document."
- Moved missing current constraints:
  - client sharing guarantees into `spec/docs/architecture.md` section 7
    "Client lifecycle";
  - standalone documentation site scope into `spec/docs/goals.md`
    "v1 scope";
  - adapter `challenge_type` parsing context into
    `spec/docs/architecture.md` section 9 "Adapter SDK".
- Updated `spec/skills/task_tracking.md` References guidance to name spec
  docs and reports, and renamed `spec/skills/report_tracking.md`'s
  "Spec/ADR amendments" section to "Spec amendments".
- Removed live ADR references from `AGENTS.md`-adjacent workflow files,
  `spec/docs/`, public docs, `CHANGELOG.md`, `pyproject.toml`,
  `scripts/release_check.py`, and source/test comments and docstrings.
  No executable behavior, signatures, or test assertions changed.
- Preserved local workflow variants (`spec/skills/work.md`, `task.md`,
  `shell.md`), untouched workflow wording, public documentation structure,
  and all historical reports and archives.

### Spec amendments

- [open] `spec/docs/architecture.md` sections 4 and 7 still describe
  `Decimal`/USD costs while current code and public docs use `Money`;
  reconcile in a separate documentation task outside ADR removal scope.

### Future-task notes

- None.

### Tooling/process

- `git grep` live scan outside preserved historical paths found zero
  remaining ADR or decision-record references.
- `uv run ./scripts/check.sh` passed: ruff, formatting, mypy, pyright,
  slotscheck, and pytest (583 passed, 7 integration tests deselected).
- Historical report markers were left unchanged; this ad-hoc upgrade did
  not resolve an existing `[open]` or `[needs-decision]` report item.
