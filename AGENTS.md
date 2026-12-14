# AGENTS.md

## Project Overview
- **Purpose:** A Python library that is a wrapper for APIs across various manga, anime, and light novel information sites.
- **Tech Stack:** Python 3.11+, `uv`, `httpx`, `beautifulsoup4` (`bs4`), `pytest`, Ruff
- **Key Directories:**
  - `src/pymoe/` — Core library source code
  - `src/pymoe/interfaces/` — Site-specific API wrappers
  - `src/pymoe/utilities/` — Shared helpers and query definitions

## Rules & Guardrails
- **Git & Remote Actions:** Do not run `git push`, create PRs, or force-push without explicit approval.
- **Destructive Changes:** Ask before deleting files or modifying project-wide configurations.
- **Secrets & Env:** Never commit `.env` files, API keys, or credentials.
- **Code Style:** Follow PEP 8 and adhere to Ruff's linting and formatting rules. Ruff is the project's sole linter and formatter (ignore any legacy `black`/`isort` entries in `pyproject.toml`).
- **Scope:** Only modify files relevant to the current task. You may read any file as needed in this project.

## Tools & Commands

### Setup
```bash
# Setup the environment
uv sync
```

### Build
```bash
# Build the project
uv build
```

### Test
No tests exist yet (mocked `httpx` tests with `pytest` are planned). When adding or running tests:
```bash
# Run the test suite
uv run pytest
```

### Lint & Format
```bash
# Lint code
uvx ruff check src/pymoe

# Auto-format code
uvx ruff format src/pymoe
```

### Docs
TBA (documentation engine has not been decided yet).

### Run Locally
Run `uv run python` from the repository root and import from `pymoe` as needed.

## Notes & Gotchas
- This is an interface-style library. Users should be able to do `from pymoe import anilist` or `from pymoe import mal`, as well as `import pymoe` and `pymoe.anilist`.
- Each interface lives in its own file under `src/pymoe/interfaces/` and must be exported in both `src/pymoe/interfaces/__init__.py` and `src/pymoe/__init__.py` (`__all__`).
- Reuse `BaseAPI` (`src/pymoe/baseclass.py`) and shared helpers (`src/pymoe/utilities/helpers.py`) where appropriate, and use `httpx` and `bs4` for HTTP requests and HTML parsing.
- Make sure all code supports Python 3.11+. We no longer support any version of Python lower than 3.11.
- Prefer cross-version solutions that do not rely on `__future__` imports if possible.