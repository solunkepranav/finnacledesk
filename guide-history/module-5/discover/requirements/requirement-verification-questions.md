# Requirements Verification Questions - Module 5

## Question 1: Token validation order
When `check_token()` validates a token, should it check the signature before or after checking if the token is expired?

A. Check signature first, then expiry (reject forged tokens even if expired)  
B. Check expiry first, then signature (save computation on expired tokens)  
C. Check both simultaneously  
D. Other (please describe)

**Recommended: A** - Checking the signature first prevents attackers from learning whether a forged token would have been valid if it hadn't expired. This avoids leaking timing information.

[Answer]:A

---

## Question 2: Invalid token return values
When `check_token()` finds an invalid token (wrong form or bad signature), the docstring says to return `("invalid", "", "")`. Should we also return empty strings for claim_id and decision when the token is expired?

A. Yes, return `("expired", "", "")` for consistency  
B. No, return `("expired", claim_id, decision)` as the docstring shows  
C. Either is acceptable  
D. Other (please describe)

**Recommended: B** - The docstring explicitly shows returning the claim_id and decision for expired tokens. This lets the caller show what the expired link was for.

[Answer]: B

---

## Question 3: Claim ID pattern validation
The docstring says "claim IDs look like EXP-0035". Should we validate that the claim_id follows this exact pattern (EXP- followed by digits)?

A. Yes, reject tokens with claim_ids that don't match the pattern  
B. No, accept any claim_id as long as it doesn't contain dots (the separator)  
C. Only check that it's not empty  
D. Other (please describe)

**Recommended: A** - The docstring specifies the form, and the test file uses EXP-#### format. Validating the pattern prevents malformed tokens from reaching the database.

[Answer]: A

---

## Question 4: Race condition window
The "first click wins" requirement uses a guarded UPDATE. If two clicks arrive at exactly the same moment, one will succeed and one will fail. Should `record_decision()` distinguish between "claim already decided" and "claim doesn't exist"?

A. Yes, check if the claim exists and return different information  
B. No, just return False for both cases (non-first click)  
C. Let the caller handle it by checking the database separately  
D. Other (please describe)

**Recommended: B** - The function signature returns only a boolean. The caller (approvals.py) manages the transaction and can check the final state if needed. Keeping it simple prevents race conditions.

[Answer]: B

---

## Assumptions

Based on the given files and docstrings, I'm making these assumptions:

1. **Signature encoding**: The HMAC signature will be encoded as lowercase hexadecimal (64 characters for SHA256's 32 bytes).

2. **Token parts separator**: Token parts (claim_id, decision, expiry, signature) are joined with dots, so none of these parts can contain a dot themselves.

3. **Decision values**: Only "approve" and "reject" are valid decision values, as shown in approvals.py's DECISIONS dict.

4. **Expiry format**: The expiry is a Unix timestamp (seconds since 1970, UTC) represented as a string of 1-12 digits.

5. **Timing-safe comparison**: We'll use `hmac.compare_digest()` for all signature comparisons to prevent timing attacks, as specified in the rules.

6. **No validation beyond token structure**: The `check_token()` function only validates token structure, signature, and expiry. It doesn't check whether the claim exists in the database or whether the stored expiry matches (approvals.py does this separately).

Please review these assumptions and provide your answers to the questions above.
