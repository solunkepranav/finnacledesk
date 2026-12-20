# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Implement the four empty functions:
- `sign()` - Generate HMAC-SHA256 signature
- `make_token()` - Build complete token with signature
- `check_token()` - Validate token structure, signature, and expiry
- `record_decision()` - Atomically record manager's decision

**Why this order:** `sign()` is the foundation used by `make_token()`, which is then validated by `check_token()`. `record_decision()` is independent and handles the database side.

## Tests to Run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify all 9 tests pass:
- Signature generation correctness
- Token creation and validation
- Handling of changed/forged tokens
- Expiry detection
- First-click-wins behavior

### Regression tests
Run `uv run pytest` to ensure all previous module tests still pass.

### Integration tests
1. `uv run approvals.py list` - Verify links are generated for waiting claims
2. `uv run approvals.py decide "<approve_link>"` - Verify first click records decision
3. Run same decide command again - Verify second click is rejected
4. `uv run check.py` - Verify all project checks pass

## What We Will Not Do

**No new files:** Only `links.py` changes. If we want to add extra tests, they would go in a new file like `tests/test_module5_extra.py`, but this is optional.

**No changes to given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged.

**No database schema changes:** The `claims` table already has the necessary columns (`status`, `decided_by`).

**No web interface work:** The approval pages (`/manager`, `/approve`) already exist and call our functions.

**No key management code:** `approvals.py` already handles creating and loading the secret key from `data/approval.key`.

## Implementation Strategy

The implementation is straightforward - each function has a clear contract in its docstring:

1. **sign()**: Use Python's `hmac` module with SHA256, return hex digest
2. **make_token()**: Join the parts with dots, append the signature
3. **check_token()**: Parse and validate each part, check signature with timing-safe comparison, check expiry
4. **record_decision()**: One UPDATE statement with WHERE clause checking status, return True if rowcount is 1

The key security properties are enforced by:
- Using `hmac.compare_digest()` for signature comparison (prevents timing attacks)
- Using guarded UPDATE with status check in WHERE clause (prevents race conditions)
- Not committing in `record_decision()` (transaction control stays with caller)
