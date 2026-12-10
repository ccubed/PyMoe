# AGENT.md

## Project Overview
- **Purpose:** A Python library that is a wrapper for APIs across various manga, anime, and light novel information sites.
- **Tech Stack:** Python 3, UV, Ruff
- **Key Directories:**
  - `src/` — Core application source code

## Rules & Guardrails
- **Git & Remote Actions:** Do not run `git push`, create PRs, or force-push without explicit approval.
- **Destructive Changes:** Ask before deleting files, dropping database tables, or modifying production configs.
- **Secrets & Env:** Never commit `.env` files, API keys, or credentials.
- **Code Style:** Follow the PEP coding style and use Ruff to verify.
- **Scope:** Only modify files relevant to the current task. You may read any file as needed in this project.

## Tools & Commands

### Setup
```bash
# Setup the Environment
uv sync
```

### Build
```bash
# Build the project
uv build
```

### Test
None Yet.

### Lint & Format
```bash
# Check types and linting
uvx ruff check src/pymoe

# Auto-format code
uvx ruff format src/pymoe
```

### Run Locally
To test locally, change to the src directory and open a python terminal. Then import code as needed from pymoe.

## Notes & Gotchas
- This is an interface style library. People should be able to do `from pymoe import anilist` or `from pymoe import mal`. They should also be able to `import pymoe` and then `pymoe.anilist`. Each interface is in its own file under `src\pymoe\interfaces`.
- Make sure all code will support python 3.11+. We no longer support any version of python lower than 3.11.
- Prefer cross version solutions that do not rely on __future__ imports if possible.