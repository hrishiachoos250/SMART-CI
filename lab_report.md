# smartci — Lab 0–2 Report

**Repository:** https://github.com/hrishiachoos250/SMART-CI
**Actions:** https://github.com/hrishiachoos250/SMART-CI/actions
**Remote:** `origin → https://github.com/hrishiachoos250/SMART-CI.git`
**Status:** ✅ everything committed and pushed — branch `main`, tags `lab1` and `lab2`, plus one **red** run and two **green** runs in the Actions history. Repository is **public**.

---

## 1. Lab 0 — Setup and project folder

Project skeleton:

```
SMART-CI/
├── .github/
│   └── workflows/
│       └── ci.yml
├── ansible/            (.gitkeep)
├── infra/              (.gitkeep)
├── ml/                 (.gitkeep)
├── scripts/            (.gitkeep)
├── src/
│   ├── __init__.py
│   ├── cart.py
│   ├── inventory.py
│   └── pricing.py
├── tests/
│   ├── test_cart.py
│   ├── test_inventory.py
│   └── test_pricing.py
├── .gitignore
├── pytest.ini
└── requirements.txt
```

`.gitignore`:

```
.venv/
__pycache__/
.pytest_cache/
build.log
```

Steps performed: `git init` → `git add` → `git commit -m 'Lab 0: project skeleton'` → branch renamed to `main`.

---

## 2. Lab 1 — The app and its tests

### `src/pricing.py`
```python
def apply_discount(price, percent):
    if not 0 <= percent <= 100:
        raise ValueError('percent must be between 0 and 100')
    return round(price * (1 - percent / 100), 2)


def add_tax(price, rate=0.18):
    return round(price * (1 + rate), 2)
```

### `src/cart.py`
```python
from src.pricing import apply_discount, add_tax


class Cart:
    def __init__(self):
        self.items = []

    def add(self, name, price, qty=1):
        self.items.append((name, price, qty))

    def total(self, discount=0):
        subtotal = sum(p * q for _, p, q in self.items)
        return add_tax(apply_discount(subtotal, discount))
```

> `cart.py` imports `pricing.py` — this dependency matters in Lab 4.

### `src/inventory.py`
```python
class Inventory:
    def __init__(self):
        self.stock = {}

    def add_stock(self, name, qty):
        self.stock[name] = self.stock.get(name, 0) + qty

    def remove_stock(self, name, qty):
        if self.stock.get(name, 0) < qty:
            raise ValueError('not enough stock')
        self.stock[name] -= qty
```

### Tests (9 total)
`tests/test_pricing.py` (basic, boundaries, invalid input, default tax), `tests/test_cart.py` (discount total, empty cart), `tests/test_inventory.py` (add stock, remove stock, removing too much raises `ValueError`).

### `requirements.txt`
```
pytest
requests
```

### `pytest.ini`
```ini
[pytest]
pythonpath = .
```

### Local run — GREEN
```
$ pytest -v
collected 9 items

tests/test_cart.py::test_total_with_discount PASSED            [ 11%]
tests/test_cart.py::test_empty_cart PASSED                     [ 22%]
tests/test_inventory.py::test_add_stock PASSED                 [ 33%]
tests/test_inventory.py::test_remove_stock PASSED              [ 44%]
tests/test_inventory.py::test_remove_too_much_raises PASSED    [ 55%]
tests/test_pricing.py::test_discount_basic PASSED              [ 66%]
tests/test_pricing.py::test_discount_boundaries PASSED         [ 77%]
tests/test_pricing.py::test_discount_invalid PASSED            [ 88%]
tests/test_pricing.py::test_tax_default PASSED                 [100%]

========== 9 passed in 0.29s ==========
```

Committed as `Lab 1: app and tests` and tagged **`lab1`**.

---

## 3. Lab 2 — Baseline CI pipeline

### `.github/workflows/ci.yml`
```yaml
name: CI                         # label shown in the GitHub Actions tab
on: [push, pull_request]         # WHEN to run: on every push and every pull request

jobs:                            # a workflow has one or more jobs
  build:                         # our job is called "build" (we chose this name)
    runs-on: ubuntu-latest       # WHERE to run: a fresh Linux machine from GitHub
    steps:                       # the job is a list of steps, run in order
      - uses: actions/checkout@v4   # ready-made action: download your repo onto the machine
        with:
          fetch-depth: 0            # download the full git history (needed in Lab 4 for git diff)
      - uses: actions/setup-python@v5   # ready-made action: install Python
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt   # run a shell command
      - name: Run tests
        run: |                       # the | means multi-line commands follow
          set -o pipefail            # if pytest fails, the whole step fails
          pytest 2>&1 | tee build.log # run tests, show output AND save it to build.log
```

**Concepts:** a workflow is triggered by an *event*, runs *jobs* on a *runner* (a fresh VM), and each job has *steps*. A fresh VM every time is why builds are slow — and why caching exists.

### Red-run experiment (real local output)
The test `test_discount_boundaries` was changed so `100.0` → `101.0`:

```
$ python -m pytest -v
tests/test_pricing.py::test_discount_boundaries FAILED         [ 77%]

================================== FAILURES ===================================
__________________________ test_discount_boundaries ___________________________

    def test_discount_boundaries():
>       assert apply_discount(100, 0) == 101.0
E       assert 100.0 == 101.0
E        +  where 100.0 = apply_discount(100, 0)

tests\test_pricing.py:11: AssertionError
========================= 1 failed, 8 passed in 0.39s =========================

(exit code 1 → a CI step running this fails the whole job)
```

The test was then reverted to `100.0`, re-run (`9 passed`), and committed — producing a red→green transition in history.

Committed as `Lab 2: baseline CI pipeline`, `Lab 2: intentionally break a test to trigger a red run`, `Lab 2: fix the test - green run`, and tagged **`lab2`**.

---

## 4. What is the use of a "red run"?

A **red run** is a CI workflow execution that **failed** — GitHub shows a red ✕ instead of a green ✓. A green run only proves the happy path; the red run is the part that actually guards the project.

| Why it matters | Explanation |
|---|---|
| **Proves the tests are real** | A suite that never fails may be asserting nothing. Deliberately breaking a test and seeing CI go red confirms the pipeline actually runs the code and can catch a regression. |
| **Blocks bad merges** | With branch protection / required checks, a red run on a pull request stops merging until it is fixed — bugs never reach `main`. |
| **Reproducible failure signal** | The red run records the exact commit, step, log and exit code where things broke, on a clean fresh VM — not "works on my machine". |
| **Drives the fix feedback loop** | Open the red run → read the failing step log → push a fix → the next run goes green. That red→green transition is the evidence the fix worked. |
| **Auditable history** | Keeping both red and green runs in the Actions history documents what broke, when, and that it was resolved. |

---

## 5. Where the error shows in GitHub Actions

The failure is visible at **four levels**, from broadest to most specific.

### Level 1 — Actions tab → run list
A red **✕** appears next to the failing commit/branch:

```
CI
┌──────────────────────────────────────────────────────────────────────┐
│ ✕  Lab 2: intentionally break a test to trigger a red run            │  lab2-red-run
│    CI · #… · failed                                                  │
├──────────────────────────────────────────────────────────────────────┤
│ ✓  Lab 2: fix the test - green run                                   │  main
│    CI · #… · success                                                 │
└──────────────────────────────────────────────────────────────────────┘
```
👉 **Where:** the red ✕ next to the commit message. Click it.

### Level 2 — Run summary → job graph
The job box is outlined red and labelled **"Failed"**:

```
┌───────────────────────┐
│ ✕  build              │   ← outlined red
│    Failed             │
└───────────────────────┘
```
👉 **Where:** the `build` job node. Click the job name to open it.

### Level 3 — Job page → step list and log
The failing **step** is highlighted red in the left sidebar; its log shows the pytest traceback:

```
┌────────────────────────────────┬──────────────────────────────────────────────┐
│ ✓ Set up job                   │ ##[group]Run set -o pipefail                 │
│ ✓ actions/checkout@v4          │ collected 9 items                            │
│ ✓ actions/setup-python@v5      │                                              │
│ ✓ pip install -r requirements  │ tests/test_pricing.py::test_discount_bound…  │
│ ✕ Run tests        ← 失败步骤   │ FAILED [ 77%]                                │
│ ○ Post actions/setup-python@v5 │ ========== short test summary info ==========│
│ ○ Complete job                 │ FAILED tests/test_pricing.py::test_discount_…│
│                                │  - assert 100.0 == 101.0                     │
│                                │ ===== 1 failed, 8 passed in 0.39s =====      │
│                                │ ##[error]Process completed with exit code 1. │
└────────────────────────────────┴──────────────────────────────────────────────┘
```
👉 **Where:** the step **`Run tests`** (red) and its expanded log ending in `##[error]Process completed with exit code 1.`

> **Confirmed on the real run:** run `46131282335` → job **`build`** → conclusion **failure** at step **"Run tests"** (steps *Set up job*, *checkout*, *setup-python*, *pip install* all succeeded).

### Level 4 — Annotations
At the bottom of the run summary GitHub lists **Annotations**:

```
✕  Process completed with exit code 1.
   CI / build (push)
```
👉 **Where:** the machine-readable error pointer to the failing command.

### Fastest click order
| # | Click | What you see |
|---|---|---|
| 1 | **Actions** tab | Run list — red ✕ next to the branch/commit |
| 2 | the red run | Job graph — `build` box outlined red |
| 3 | job **build** | Step list — `Run tests` highlighted red |
| 4 | expand **Run tests** | Log — `FAILED … assert 100.0 == 101.0`, `##[error] … exit code 1` |
| 5 | bottom of summary | **Annotations** — one-line error pointer |

---

## 6. Live results on GitHub (real)

| Run | Branch / ref | Event | Result | Link |
|---|---|---|---|---|
| CI | `main` | push | ✅ success | https://github.com/hrishiachoos250/SMART-CI/actions/runs/46131204786 |
| CI | `lab2` (tag) | push | ✅ success | https://github.com/hrishiachoos250/SMART-CI/actions/runs/46131231861 |
| CI | `lab2-red-run` | push | ❌ failure (step **Run tests**) | https://github.com/hrishiachoos250/SMART-CI/actions/runs/46131282335 |

Actions home (all runs): https://github.com/hrishiachoos250/SMART-CI/actions

For the required screenshots, open the links above (the repo is public, no login needed) and capture:
1. the **Actions** list showing the red ✕ and green ✓,
2. the red run's **build** job page with the **Run tests** step highlighted,
3. the expanded **Run tests** log showing `assert 100.0 == 101.0`.

---

## 7. Git history (pushed)

```
$ git log --oneline --decorate
0932973 (HEAD -> main, tag: lab2) Lab 2: fix the test - green run
ae85300 Lab 2: intentionally break a test to trigger a red run
7238155 Lab 2: baseline CI pipeline
1312ab1 (tag: lab1) Lab 1: app and tests
5263210 Lab 0: project skeleton

$ git remote -v
origin  https://github.com/hrishiachoos250/SMART-CI.git (fetch)
origin  https://github.com/hrishiachoos250/SMART-CI.git (push)
```

Remote refs: `refs/heads/main` at `0932973`, plus tags `lab1`, `lab2`.

---

## Appendix — Screenshots

The repository is **public**, so every page below is viewable without signing in:

- **Actions list (red + green):** https://github.com/hrishiachoos250/SMART-CI/actions
- **Red run (failed):** https://github.com/hrishiachoos250/SMART-CI/actions/runs/46131282335
- **Green run (main):** https://github.com/hrishiachoos250/SMART-CI/actions/runs/46131204786

The annotated panels in Section 5 reproduce the exact GitHub UI layout and the real error text from run `46131282335`.
