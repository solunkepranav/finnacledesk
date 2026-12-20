# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that enable secure manager approval decisions. Each approval link carries an HMAC-SHA256 signature that prevents forgery, and the system enforces that only the first click on any link (approve or reject) takes effect, even if multiple clicks arrive simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the given key, returning 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected HMAC output for a known payload and key, is deterministic, changes when the payload or key changes, and contains only hex characters.

### FR2: Token Creation
`make_token(claim_id, decision, expires_at, key)` assembles a complete token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC of the first three parts joined by dots.

**Test:** `test_a_good_link_works()` verifies the token has the correct format with four dot-separated parts and validates successfully when checked.

### FR3: Token Validation - Structure and Signature
`check_token(token, key, now)` validates that:
- The token has exactly four dot-separated parts
- The claim_id matches pattern `EXP-` followed by digits
- The decision is either "approve" or "reject"
- The expiry is 1-12 digits representing a Unix timestamp
- The signature is exactly 64 hexadecimal characters
- The signature matches the HMAC of the first three parts

Invalid tokens return `("invalid", "", "")`. Signature comparison uses `hmac.compare_digest()` to prevent timing attacks that could reveal how much of a forged signature was correct.

**Test:** `test_a_changed_letter_is_refused()` verifies that changing any character in any part invalidates the token. `test_a_link_signed_with_another_key_is_refused()` verifies that tokens signed with a different key are rejected. `test_a_badly_formed_token_is_refused()` verifies that malformed tokens are rejected.

### FR4: Token Validation - Expiry
`check_token()` treats a token as expired if the current time (`now`) is at or after the expiry timestamp. Expired tokens return `("expired", claim_id, decision)` - the claim_id and decision are returned so the caller can show what the expired link was for.

**Test:** `test_an_expired_link_is_refused()` verifies that tokens with expiry in the past or equal to `now` are marked as expired.

### FR5: Atomic Decision Recording (First Click Wins)
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still in `manager_review` status. It uses a single guarded UPDATE statement:

```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

The function returns `True` if the UPDATE changed a row (this click was first) and `False` if it changed nothing (already decided or claim doesn't exist). This approach prevents race conditions: if two clicks arrive at the same moment, only one UPDATE will find `status = 'manager_review'` and succeed.

The function does not commit - `approvals.py` manages the transaction.

**Test:** `test_the_first_click_records_the_decision()` verifies the first click updates the status and decided_by fields correctly. `test_a_second_click_changes_nothing()` verifies that a second click (even with a different decision) returns False and leaves the first decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` verifies that claims not in manager_review status are never updated.

## Guardrails

### G1: Timing Attack Prevention
Signature comparisons must use `hmac.compare_digest()`, never `==`. Direct comparison would take different amounts of time depending on where the first mismatch occurs, allowing an attacker to guess the signature byte-by-byte by measuring response times.

**Enforcement:** Code review before testing. The implementation must import and use `hmac.compare_digest()` for all signature checks.

### G2: Race-Free Decision Recording
The decision recording must use a single atomic UPDATE with the status check in the WHERE clause. Reading the status first and then writing would create a race condition window where two clicks could both pass the read check.

**Enforcement:** Code review before testing. The `record_decision()` function must contain exactly one UPDATE statement with `status = 'manager_review'` in the WHERE clause, and must check the row count to determine the return value.

### G3: Transaction Management
`record_decision()` must not commit. The caller (`approvals.py`) owns the transaction and decides when to commit or rollback, allowing it to update the `approval_requests` table atomically with the claims status change.

**Enforcement:** Code review before testing. The implementation must not call `conn.commit()` or use context managers that auto-commit.

### G4: Key Security
The signing key must never be printed, logged, or committed to version control. `data/approval.key` is already in `.gitignore`.

**Enforcement:** Pre-commit check runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files to detect any keys. `git check-ignore data/approval.key` confirms the key file is ignored.

## Success Criteria

The module is complete when:
1. All 9 tests in `tests/test_module5.py` pass
2. All existing tests (previous modules) still pass
3. `uv run approvals.py list` shows a waiting claim with working links
4. `uv run approvals.py decide "<link>"` records the decision on first click and rejects the second
5. `uv run check.py` passes all checks
