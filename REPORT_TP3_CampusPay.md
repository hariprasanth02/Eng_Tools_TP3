# TP 3 — Student Team Report: TDD Relay & CampusPay

**Course:** Engineering Tools — Session 3 (CM3)  
**Institution:** EPITA — School of Engineering and Computer Science  
**Instructor:** Ismail Lachheb  

---

## 👥 Team Information

| Role | Student Full Name | EPITA Login | GitHub Username | Assigned Lead Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| **Student A** | HARI PRASANTH BANDLA | `[hari-prasanth.bandla@epita.fr]` | `@[hariprasanth02]` | Cycle 1 Tests (RED) & Cycle 3 Logic (GREEN) |
| **Student B** | [Aravind Reddy Pulakanti] | `[aravind-reddy.pulakantiepita.fr]` | `@[aravind9848]` | Cycle 2 Tests (RED) & Cycle 1 Logic (GREEN) |
| **Student C** | Bangaraiahgari Moksheswar Reddy | `[moksheswar-reddy.bangaraiahgari@epita.fr ]` | `@[Moksheshwar-33]` | Cycle 3 Tests (RED) & Cycle 2 Logic (GREEN) |

- **Team / Group ID:** `[DSA GROUP 2]`
- **Team GitHub Repository:** `https://github.com/hariprasanth02/Eng_Tools_TP3`

---

## Part 1: Scaffolding, PyTest Setup & Fixture Architecture

### 1. PyTest Fixture Lifecycle (`yield` vs `return`)
*Explain why your `empty_repo` fixture in `conftest.py` uses `yield` instead of a plain `return`. Describe what happens before the `yield`, during test execution, and after the `yield`:*

> **Answer:**
> The `empty_repo` fixture uses `yield` to separate setup from teardown. Before `yield`, a new `WalletRepository` is created with an empty dictionary. During the test, pytest injects that repository into the test function, allowing wallets to be added, retrieved or transferred. After the test finishes, pytest resumes the fixture and executes `repo.clear()`, including when the test fails. A plain `return` would provide the repository but would not execute teardown code placed after it. The `funded_repo` fixture depends on `empty_repo` and populates Alice with 5000 cents (boursier) and Bob with 2000 cents (standard).

### 2. State Isolation & Flaky Tests
*Why is state isolation between tests critical? What would happen if `empty_repo` were scoped as `scope="session"` and tests mutated the same dictionary without cleanup?*

> **Answer:**
> State isolation ensures each test starts from a predictable repository and does not depend on execution order. With session scope and no cleanup, tests would share the same dictionary: previously added IDs could trigger duplicate-account errors, and transfers could change balances expected by later tests. This could produce order-dependent, flaky failures. Function-scoped fixtures create a fresh repository for each test, while teardown clears its contents.

---

## Part 2: TDD Cycle 1 — Models, Validation & Parametrization

**Tests Lead (RED):** Student A  
**Logic Implementer (GREEN):** Student B  

### 1. Inventory of Tests Designed for Cycle 1

| Test Function Name | Targeted Function / Class | Assertion Type / Expected Behavior |
| :--- | :--- | :--- |
| `test_wallet_creation_valid` | `Wallet` | Valid attributes initialization |
| `test_wallet_creation_negative_balance_raises` | `Wallet` | `NegativeBalanceError` on negative balance |
| `test_wallet_creation_invalid_profile_raises` | `Wallet` | `InvalidProfileError` for an invalid profile |
| `test_calculate_discount_negative_amount_raises` | `calculate_discount` | `ValueError` for a negative amount |
| `test_calculate_discount_valid` | `calculate_discount` | Parametrized discount calculations |
| `test_calculate_discount_invalid_profile_raises` | `calculate_discount` | `InvalidProfileError` on unrecognized profile |

Six test functions produce ten test cases. Parametrization runs each discount scenario independently and identifies failing inputs separately.

### 2. Parametrized Discount Matrix
*Paste the code snippet of your `@pytest.mark.parametrize` test:*

```python
@pytest.mark.parametrize(
    "amount_cents, profile, expected_discount",
    [
        (1000, "boursier", 200),
        (1555, "boursier", 311),
        (1000, "standard", 0),
        (0, "boursier", 0),
        (0, "standard", 0),
    ],
)
def test_calculate_discount_valid(amount_cents: int, profile: str, expected_discount: int):
    result = calculate_discount(amount_cents, profile)
    assert result == expected_discount
```

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `4880c3c` — *Commit message: `Student A Cycle 1 done`*
- **Commit SHA for Passing Logic (GREEN):** `4883325` — *Commit message: `implemented wallet validation and discount logic`*

---

## Part 3: TDD Cycle 2 — In-Memory Store & Atomic Transfers

**Tests Lead (RED):** Student B  
**Logic Implementer (GREEN):** Student C  

### 1. Inventory of Tests Designed for Cycle 2

| Test Function Name | Targeted Requirement | Expected Behavior |
| :--- | :--- | :--- |
| `test_add_and_get_wallet` | Storage & Retrieval | Store and retrieve wallet by ID |
| `test_add_duplicate_wallet_raises` | Deduplication | `DuplicateAccountError` on existing ID |
| `test_transfer_success` | Transfer logic | Funds moved accurately between accounts |
| `test_transfer_insufficient_funds_leaves_balances_untouched` | Atomicity guarantee | State unchanged on transfer failure |
| `test_get_nonexistent_wallet_raises` | Unknown account | `AccountNotFoundError` |
| `test_transfer_negative_amount_raises` | Amount validation | `ValueError` for a negative amount |
| `test_transfer_to_self_raises` | Self-transfer validation | `ValueError` for identical accounts |
| `test_transfer_unknown_account_raises` | Account validation | `AccountNotFoundError` for unknown sender |

Eight test functions produce eight test cases. The RED run produced three failures and five fixture errors; the GREEN run passed all eight tests.

### 2. Atomic Transfer Verification
*Paste the code of your test proving that no funds were deducted when a transfer failed:*

```python
def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob.epita", "alice.epita", 9999)

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
```

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `101eb7a` — *Commit message: `add tests for repo storage`*
- **Commit SHA for Passing Logic (GREEN):** **Pending verification** — retrieve the actual SHA and message with `git log -1 --format="%H %s" -- src/campuspay/repository.py`. All eight repository tests passed.

---

## Part 4: TDD Cycle 3 — External Isolation & Mocking with `monkeypatch`

**Tests Lead (RED):** Student C  
**Logic Implementer (GREEN):** Student A  

### 1. Inventory of Tests Designed for Cycle 3

| Test Function Name | Mock Target | Simulating Scenario |
| :--- | :--- | :--- |
| `test_notification_missing_api_key_raises` | `monkeypatch.delenv` | Missing `CAMPUSPAY_API_KEY` |
| `test_notification_success_mocked` | `monkeypatch.setattr` | Fake HTTP 200 without network |
| `test_notification_network_failure_handled` | `monkeypatch.setattr` | `requests.exceptions.ConnectionError` |
| `test_pay_with_discount_success` | Mocked post + funded repo | End-to-end payment with discount |
| `test_notification_http_500_raises` | `monkeypatch.setattr` | Fake HTTP 500 raises `NotificationFailedError` |
| `test_pay_with_discount_insufficient_funds_raises` | Funded repo + `monkeypatch.setenv` | Insufficient funds raises an exception and leaves balance unchanged |

Six test functions produce six test cases.

### 2. Network Isolation Proof
*Explain how your test proves that no real network packets were transmitted during test runs:*

> **Answer:**
> The tests replace `requests.post` with local Python functions using `monkeypatch.setattr`. The success mock checks the Bearer authorization header and student ID and returns a `DummyResponse` with status 200. Other mocks raise `requests.exceptions.ConnectionError` or return status 500, so the real HTTP client is not invoked on these paths. `monkeypatch.setenv` supplies a fake API key, while `monkeypatch.delenv` simulates missing configuration. The missing-key and insufficient-funds paths raise before an HTTP request is needed. Pytest restores patched attributes and environment variables after each test. The tests therefore isolate the notification gateway without requiring credentials or connectivity; this is code-level isolation, not a packet-capture measurement. The network-error implementation includes the original exception text to satisfy the test matching `unreachable`, extending the starter’s specified error message.

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `eaac53f57dab403b6d93b5070411021bf4437c41` — *Commit message: `test(cycle3): add mocked notification and integration payment tests`*
- **Commit SHA for Passing Logic (GREEN):** `f5c313a2b8d569b6844998b909307955b4c42c43` — *Commit message: `feat(cycle3): implement PaymentService with resilient error handling`*

---

## Part 5: Quality Gate & Coverage Report

Requested coverage command:
```bash
uv run pytest --cov=src --cov-branch --cov-report=term-missing
```

Actual command executed: `uv run python -m pytest --cov=campuspay --cov-branch --cov-report=term-missing`. The measured package was `src/campuspay`.

```text
Name                          Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------
src\campuspay\__init__.py         5      0      0      0   100%
src\campuspay\exceptions.py      16      0      0      0   100%
src\campuspay\repository.py      29      0     10      0   100%
src\campuspay\service.py         32      0      6      0   100%
src\campuspay\wallet.py          20      0     10      0   100%
-------------------------------------------------------------------------
TOTAL                           102      0     26      0   100%
Required test coverage of 85.0% reached. Total coverage: 100.00%
============================================================================ 24 passed in 0.34s =============================================================================
```

- **Final Branch Coverage Percentage:** **100%** (26/26 branches)

