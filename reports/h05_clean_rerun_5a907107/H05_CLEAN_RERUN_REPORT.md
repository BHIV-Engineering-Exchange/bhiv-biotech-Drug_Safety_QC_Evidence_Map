# H-05 Independent Clean Regression Verification Report

- **Repository:** `BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map`
- **Target commit (`HEAD`):** `5a90710785053084653e6dfb1aa82924157b5fdd` (verified unchanged before and after testing)
- **Evidence directory:** `c:\Users\Microsoft\.gemini\antigravity\scratch\company-antigravity-ai\ayushman-audit\h05-clean-rerun-5a907107`
- **Verification date (UTC):** `2026-12-31`
- **H-05 formal status decision:** **Not updated here** — passing reruns supply independent reproducible evidence for Aman's review; formal closure remains Aman's decision.

## 1. Environment & Dependency Record

- **Operating system:** `Microsoft Windows NT 10.0.26300.0`
- **Python version:** `Python 3.12.7` (isolated virtual environment `venv\Scripts\python.exe`)
- **Clone method:** Fresh `git clone --no-checkout` from GitHub, detached checkout of exact commit `5a90710785053084653e6dfb1aa82924157b5fdd`
- **Installation method:** `python -m pip install -r requirements.txt` (exit `0`; `python -m pip check`: `No broken requirements found.`)
- **Installed packages:**
  - `pytest==9.2.0`
  - `pytest-asyncio==1.5.0`
  - `hypothesis==6.179.0`
  - `colorama==0.4.6`
  - `iniconfig==2.3.1`
  - `packaging==26.4`
  - `pluggy==1.7.0`
  - `Pygments==2.21.1`
  - `sortedcontainers==2.4.0`
  - `typing_extensions==4.16.0`
  - `pip==24.2`

*(Full install output, `pip check`, and `pip list` are preserved in `logs/01_env_and_install.log`.)*

## 2. Working-Tree Cleanliness & Case-Collision Note

- **Before and after testing:** `git rev-parse HEAD` returned `5a90710785053084653e6dfb1aa82924157b5fdd`.
- **`git status --short` (before and after):**
  ```text
   M REVIEW_PACKET.md
   M TEST_RESULTS.md
  ```
- **Cause:** Known Windows NTFS case-collision between committed pairs (`REVIEW_PACKET.md`/`review_packet.md` and `TEST_RESULTS.md`/`test_results.md`). No files were edited, created inside `clone/`, committed, or pushed. `PYTHONDONTWRITEBYTECODE=1` was set so no `.pyc` files were left in `clone/`.

## 3. Documented Test Scope & Execution Results

Commands match `.github/workflows/tests.yml`:

| Run | Command | Start (UTC) | End (UTC) | Exit Code | Result | Skipped / Failed | Raw Log |
|---|---|---|---|---|---|---|---|
| Full Suite #1 | `python -m pytest -q --import-mode=importlib` | `2026-12-31T06:53:09.854695+00:00` | `2026-12-31T06:53:12.182627+00:00` | `0` | **`82 passed, 4 subtests passed in 0.88s`** | `0` skipped / `0` failed | `logs/02_full_suite_run1.log` |
| Full Suite #2 | `python -m pytest -q --import-mode=importlib` | `2026-12-31T06:53:12.183627+00:00` | `2026-12-31T06:53:13.424304+00:00` | `0` | **`82 passed, 4 subtests passed in 0.37s`** | `0` skipped / `0` failed | `logs/03_full_suite_run2.log` |
| FAERS-Specific | `python -m pytest faers/tests/test_faers_modules.py -q` | `2026-12-31T06:53:13.425303+00:00` | `2026-12-31T06:53:14.398543+00:00` | `0` | **`20 passed, 4 subtests passed in 0.10s`** | `0` skipped / `0` failed | `logs/04_faers_suite.log` |

### Observed Warnings
All three runs emitted the same single non-failing deprecation warning to `stderr` (`769` bytes):
```text
pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
```

## 4. Comparison: Independent Clean Rerun vs. Previously Reported CI & Historical Evidence

| Evidence Source | Target Commit | Environment | Full Suite | FAERS-Specific |
|---|---|---|---|---|
| **This independent clean rerun** | `5a90710785053084653e6dfb1aa82924157b5fdd` | Windows 11, Python `3.12.7`, `pytest 9.2.0`, `requirements.txt` | `82 passed, 4 subtests` (×2: `0.88s`, `0.37s`) | `20 passed, 4 subtests` (`0.10s`) |
| **GitHub Actions CI** (`52901412792`, `52901411335`) | `5a90710785053084653e6dfb1aa82924157b5fdd` | `ubuntu-latest`, Python `3.14`, `pip install pytest` | `success` (no count extracted) | `success` (no count extracted) |
| **Earlier author-reported external rerun** (`C:\Users\jadha\BHIV_H05_Independent_Clone`) | `61169c91b1c0cbb7e272e83d301ac1d812f93001` | Windows, Python `3.10.11`, `pytest 9.2.0` | `82 passed, 4 subtests` (×2: `2.07s`, `1.27s`) | `20 passed, 4 subtests` (`0.97s`) |

## 5. Limitations & Boundaries
- **OS/Python delta vs. CI:** This rerun used Windows + Python `3.12.7` + `requirements.txt`, whereas GitHub Actions CI runs `ubuntu-latest` + Python `3.14` + `pip install pytest`.
- **Mocked pipeline tests:** Passing FAERS tests verify mocked/offline pipeline and module behavior; they do not establish live OpenFDA API execution provenance (`H-03`).
- **Historical records unchanged:** This rerun does not recover missing historical pipeline command-to-output linkage (`H-03`) or missing timestamps/environment headers on historical `clean_snapshot_*.txt` files (`H-04`).
- **No source/PR mutations:** Target commit `5a907107...` was not modified; nothing was committed, pushed, or merged.

## 6. SHA-256 Manifest (`logs/`)

| File | Bytes | SHA-256 |
|---|---|---|
| `logs/01_env_and_install.log` | `9,565` | `83B62C6EF80509C7FB644C08F9FDACA5AFB7B0E89DFB088B140ED5C74D35C801` |
| `logs/02_full_suite_run1.log` | `1,386` | `E2B1D9FC49D006770807426D350468B2EB2A0690C1D4F495726EB054FEE80B41` |
| `logs/03_full_suite_run2.log` | `1,386` | `DD71C7055957363D035AD9859026AF8B75BE4FA0845A107913EED5BD24F49040` |
| `logs/04_faers_suite.log` | `1,316` | `B8B8902E58DFA35671D3A94B200FC9D28BD5BBA904089A6C13853EADF5B8A23C` |
