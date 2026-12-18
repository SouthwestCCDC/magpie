# Agent instructions for Magpie

Magpie is a content-addressed artifact storage service with mutable tags. One container runs Caddy (static file
serving and `forward_auth`) and FastAPI (uploads, tags, auth validation). The filesystem is the source of truth for
artifacts; SQLite stores tokens only.

Branch from and target `default` (not `main` or `master`).

## AI disclosure

Disclose AI-generated content that humans might attribute to a person: GitHub issues, PR descriptions, GitHub
comments, documentation, substantive commit messages, and extensive narrative docstrings. No disclosure is needed for
code, config, trivial edits, or mechanical git operations.

- **Commits:** `Co-Authored-By:` trailer identifying the tool (and model when known)
- **Docs:** admonition or footer note
- **Issues/comments:** brief closing line

## Key docs

| Topic | Path |
|---|---|
| Architecture and storage layout | `docs/architecture.md` |
| API backward-compatibility policy | `docs/api-compatibility.md` |
| Configuration and environment variables | `docs/configuration.md` |
| CLI usage and workflows | `docs/user-guide.md` |
| Server and client installation | `docs/installation.md` |
| Issue labels, triage, PR workflow | `CONTRIBUTING.md` |

## Risk levels

Classify changes by risk before implementing:

- **High:** Auth and token handling, `forward_auth` (`/api/v1/auth/validate`), token generation/storage, installer
  safety gates (`scripts/magpie-deploy.sh`). Keep changes small; security-focused review and test coverage are
  mandatory.
- **Medium:** Storage operations (atomic writes, locking, path traversal), API endpoints, hash computation. Verify
  idempotency.
- **Lower:** CLI formatting, docs, test fixtures.

## Commands and testing

Prefer `just` recipes (`just --list`):

```bash
just lint              # ruff check .
just fmt-check         # ruff format --check .
just security          # bandit -r src/magpie
just test-unit         # unit tests
just test-integration  # integration tests
just test-ci           # all non-e2e tests with coverage
just lint-shell        # bash -n + shellcheck on tracked shell scripts
just validate-caddy    # caddy validate on tracked Caddyfiles (requires Docker)
just e2e               # end-to-end tests (requires Docker)
```

- `just e2e` manages its own isolated Docker Compose stack via `tests/e2e/conftest.py`; do not run `docker compose up`
  beforehand.
- `scripts/test_upgrade_561b.sh` is a separate root-required, destructive live upgrade/rollback test (not part of
  `just e2e` or CI). It no-ops unless `MAGPIE_RUN_LIVE_UPGRADE_TEST=1` is set and supports `--only-upgrade` /
  `--only-rollback`.
- When changing dependencies in `pyproject.toml`, verify `uv lock --check` passes.

## Code conventions

- Python 3.13+, `uv` for package management, `ruff` (line length 100, isort enabled).
- Public functions must have type hints using Python 3.13 built-in types (`list[str]`, `dict[str, Any]`, `str | None`).
- Catch specific exceptions (never bare `except:`). FastAPI endpoints use `Depends()` for auth/storage and Pydantic
  models for request/response schemas; CLI commands present user-friendly error messages.
- Use plain ASCII (no emojis in code or docs unless requested).

### Architecture invariants

- **Filesystem is source of truth:** no database for artifacts; storage writes must be atomic and guard against path
  traversal.
- **CLI vs server separation:** client CLI (`src/magpie/cli/`) must not import server internals (`src/magpie/server/`).
- **Config precedence:** file (`~/.magpie/config.toml`) < env (`MAGPIE_*`) < CLI args.
- **Hash addressing:** 8-character SHA-256 prefix. Duplicate uploads return the existing hash, update `latest`, and
  warn about `--amend`.

## Installer safety-gate convention

`scripts/magpie-deploy.sh` safety gates -- checks that stop a security- or data-affecting mistake (e.g. the
trusted-proxies lockout gate on `update`) -- must be acknowledged with a named, specific flag
`--accept-<specific-thing>` (e.g. `--accept-empty-trusted-proxies`), never a blanket `--force`/`--bypass-safety-checks`
that would silently swallow future gates too. Some gates deliberately have no bypass. Routine confirmations (overwrite
prompts, uninstall, etc.) keep using `--yes`/`--force`/`--noninteractive`. Where applicable, persist the ack (e.g. in
`.env`) so the gate fires once, not on every run.

## Commits

Use conventional commits with a scope: `type(area): brief description` (e.g. `feat(cli): ...`, `fix(storage): ...`,
`docs(agents): ...`).

## Reviewing PRs

- Comment only when confident (>80%) an issue exists.
- Label findings **CRITICAL** (blocks merge: auth bypass, token exposure, path traversal, missing upload validation,
  data loss, breaking API changes), **IMPORTANT** (missing error handling, inadequate tests, convention violations), or
  **SUGGESTION**.
- CI already runs `ruff check`, `ruff format --check`, `bandit`, `pip-audit`, and unit/integration/E2E tests. Do not
  repeat their findings; name the tool instead.
- Check architecture invariants (filesystem truth, CLI/server separation, config precedence, API compatibility).
- For PRs over 10 files or 400 lines, note it and suggest a second review pass.
