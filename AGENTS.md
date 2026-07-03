# AGENTS.md

## Cursor Cloud specific instructions

### What this project is
Cinescope API is a Python **pytest API test-automation suite** (not a runnable web service). It
exercises the remote, hosted Cinescope APIs defined in `constants.py`:
- Auth: `https://auth.dev-cinescope.coconutqa.ru`
- Movies: `https://api.dev-cinescope.coconutqa.ru`
- Payment: `https://payment.dev-cinescope.coconutqa.ru`

There is nothing to build or serve locally — "running the app" means running the tests / making
API calls against those live endpoints, so outbound network access is required.

### Environment
- Python 3.12 with a virtualenv at `.venv` (the update script creates it and installs
  `requirements.txt`). Run tools via `.venv/bin/python` / `.venv/bin/pytest`.
- Super-admin credentials are hard-coded in `resources/user_creds.py`; no `.env` is required
  (`conftest.py` calls `load_dotenv()` but the suite works without one).

### Running
- Full suite: `.venv/bin/python -m pytest`
- Single test: `.venv/bin/python -m pytest tests/api/test_movies.py::TestMoviesAPIHappyPath::test_create_movie`
- Parallel: `pytest -n auto` (pytest-xdist is installed).
- There is no lint config in this repo (no flake8/ruff/black config); pytest is the only check.

### Known gotcha (API drift — not an environment problem)
The live Auth API now returns **HTTP 201** on `POST /login`, but the framework's
`AuthAPI.authenticate()` / `login_user()` hard-code `expected_status=(200,)`
(`utils/api/auth_api.py`). As a result every fixture that logs in (`super_admin`, etc.) raises
`ValueError: Unexpected status code: 201. Expected: (200,)`, so all 29 tests currently ERROR out
of the box. This is a test-code/API mismatch, not a setup issue — authentication itself succeeds
and returns a valid JWT. Do not treat these errors as an environment failure.

### Note (there is a folder `constants/` and a file `constants.py`)
`from constants import ...` resolves to the top-level `constants.py` module (the `constants/`
namespace package has lower import precedence), so both can coexist.
