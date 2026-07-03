# Cinescope API — Agent Notes

## Cursor Cloud specific instructions

### What this repo is
This is a **pytest-based API test suite** (not a runnable service). It exercises the remotely-hosted Cinescope backend at `*.dev-cinescope.coconutqa.ru` (Auth, Movies/Core, Payment). There is **no local server/DB to start** — tests make live HTTP calls, so **outbound internet access is required**.

### Environment
- Python 3.12. The update script provisions a virtualenv at `.venv/` and installs `requirements.txt`. Activate it with `source .venv/bin/activate` before running anything.
- `python3-venv` is a system package (already present in the VM snapshot); it is not part of `requirements.txt`.

### Running
- Full suite: `pytest` (config in `pytest.ini` enables live INFO logging; `custom_requester` prints each call as a copy-pasteable `curl`).
- Parallel: `pytest -n auto` (pytest-xdist installed). HTML report: `pytest --html=report.html --self-contained-html`.

### Known caveat (not an environment problem)
- The live Auth API currently returns **`201`** for `POST /login`, but `AuthAPI.login_user` / several tests expect **`200`**, so `super_admin`-dependent fixtures error out with `ValueError: Unexpected status code: 201. Expected: (200,)`. This is a test-vs-live-API mismatch, not a setup issue. Auth itself succeeds (a JWT is returned). Do not "fix" the environment for this.
- Super-admin credentials are hardcoded in `resources/user_creds.py`; `conftest.py` also calls `load_dotenv()`, so a `.env` (gitignored) can override secrets if needed.

### Lint / build
- No linter (flake8/ruff) or build step is configured. `python -m py_compile` can be used as a basic syntax check.
