# Code Generation Plan - Module 5

## Implementation Steps

### Step 1: Import required modules
- [x] Add imports for `hmac`, `hashlib`, and `re` at the top of `links.py`

**Why:** `hmac` and `hashlib` are needed for signature generation and comparison. `re` is needed for validating the token structure (claim ID pattern, decision values, expiry format, signature format).

---

### Step 2: Implement `sign()` function
- [x] Create HMAC object with SHA256 algorithm using the key
- [x] Update HMAC with payload encoded as UTF-8 bytes
- [x] Return the hexadecimal digest as a lowercase string

**Why:** This is the foundation for all token security. HMAC-SHA256 produces a 32-byte (256-bit) hash, which becomes 64 hex characters. We use UTF-8 encoding because the payload contains text (claim_id, decision, expiry).

**Security note:** We use HMAC instead of plain SHA256 because HMAC is designed for message authentication with a secret key.

---

### Step 3: Implement `make_token()` function
- [x] Join claim_id, decision, and expires_at with dots to create the payload
- [x] Call `sign()` to generate the signature for this payload
- [x] Join the payload and signature with a dot to create the final token
- [x] Return the complete token

**Why:** The token structure is `claim_id.decision.expires_at.signature`. The signature covers only the first three parts, not itself, which is standard for digital signatures.

---

### Step 4: Implement `check_token()` function - Part A: Structure validation
- [x] Split the token by dots and check there are exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and signature from the parts
- [x] Validate claim_id matches pattern `^EXP-\d+$` (EXP- followed by one or more digits)
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str matches pattern `^\d{1,12}$` (1 to 12 digits)
- [x] Validate signature matches pattern `^[0-9a-f]{64}$` (exactly 64 hex characters, lowercase)
- [x] If any validation fails, return `("invalid", "", "")`

**Why:** We validate the token structure before doing cryptographic operations. This catches obviously malformed tokens early and prevents passing bad data to the HMAC comparison.

**Pattern details:**
- Claim ID: Must be EXP- format as shown in tests
- Decision: Only the two valid values from approvals.py
- Expiry: Unix timestamps are numeric, 1-12 digits covers all reasonable dates
- Signature: SHA256 produces exactly 32 bytes = 64 hex characters

---

### Step 5: Implement `check_token()` function - Part B: Signature verification
- [x] Reconstruct the payload by joining claim_id, decision, and expiry_str with dots
- [x] Call `sign()` to compute the expected signature
- [x] Use `hmac.compare_digest()` to compare expected signature with the token's signature
- [x] If signatures don't match, return `("invalid", "", "")`

**Why:** We use `hmac.compare_digest()` instead of `==` to prevent timing attacks. A regular comparison would return False as soon as it finds a mismatched character, and an attacker could measure how long the comparison takes to guess the signature byte-by-byte. `compare_digest()` always takes the same time regardless of where the mismatch is.

---

### Step 6: Implement `check_token()` function - Part C: Expiry check
- [x] Convert expiry_str to an integer (expires_at)
- [x] Compare `now` with `expires_at`
- [x] If `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

**Why:** We check expiry last, after validating the signature. This prevents an attacker from learning whether a forged token would have been valid if it hadn't expired. We return the claim_id and decision for expired tokens (not empty strings) so the user can see what the expired link was for.

---

### Step 7: Implement `record_decision()` function
- [x] Execute a guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass `new_status` and `claim_id` as parameters
- [x] Get the cursor's `rowcount` after the UPDATE
- [x] Return `True` if rowcount is 1 (this click was first), `False` otherwise (rowcount is 0)
- [x] Do NOT call `conn.commit()`

**Why:** The WHERE clause includes `status = 'manager_review'`, which enforces "first click wins". Only one click will find the status still set to 'manager_review'; all other clicks will find it already changed to 'approved' or 'rejected' and will update zero rows.

**Race condition safety:** Even if two clicks arrive at exactly the same millisecond, the database serializes the UPDATEs. One will execute first and change the status; the other will then find the status already changed and update zero rows.

**Transaction control:** We don't commit because approvals.py needs to also update the approval_requests table. Both updates must happen together (atomically), so the caller manages the transaction.

---

## Verification Steps

After implementation:
- [ ] Run `uv run pytest tests/test_module5.py` - all 9 tests should pass
- [ ] Run `uv run pytest` - all previous module tests should still pass
- [ ] Run `uv run check.py` - all checks should pass
- [ ] Test integration with `uv run approvals.py list` and `decide`

## Checklist Items Addressed

**Signatures compared with hmac.compare_digest:** ✓ Step 5 uses `hmac.compare_digest()` for all signature comparisons

**One guarded UPDATE:** ✓ Step 7 uses a single UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` and checks rowcount

**record_decision doesn't commit:** ✓ Step 7 explicitly notes not to call `conn.commit()`
