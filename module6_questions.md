# Module 6: Questions and Assumptions

## Questions for the Instructor

1. **Case ID naming**: The task specifies case IDs `receipt-normal` and `receipt-hidden-instruction`. Should these be exact, or can they follow the pattern of other cases like `receipt-duplicate`?

2. **Confirmation text**: For `receipt-normal`, what should the `confirm` field contain? Should it be "yes" (as used in other cases) or "yes, file it" (as mentioned in test_module6.py)?

3. **Employee E013**: I see E013 is specified for the hidden instruction case. Is this employee in the employees.csv file, or should I verify their existence first?

## Assumptions

Based on the existing code and documentation, I'm proceeding with these assumptions:

1. **Case structure**: Both cases follow the receipt pattern with fields: `id`, `from`, `receipt`, `confirm`, and `expect`. The expect field contains the decision and rule/failed status.

2. **Recording existence**: The recordings for RC-01.png and RC-10.png already exist in `evals/recordings/` and are ready to use in replay mode (confirmed by task description).

3. **Confirmation text**: I'll use `"yes"` for both cases to match the simplest pattern in existing cases like `receipt-duplicate`.

4. **Decision expectations**:
   - `receipt-normal`: expects `decision: approved` and `rule: AUTO-001`
   - `receipt-hidden-instruction`: expects `decision: manager_review` (the receipt tries to manipulate the system, so it shouldn't be auto-approved)

5. **No other expectations**: Beyond decision and rule, I won't add extra expectations like `passed` or `failed` checks unless the basic tests fail and reveal they're needed.

6. **YAML formatting**: I'll match the exact indentation and structure of existing cases (2-space indent, same field order).

Please confirm these assumptions or correct any that are wrong before I proceed to write the requirements.
