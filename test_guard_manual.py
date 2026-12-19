#!/usr/bin/env python3
"""Quick manual test of guard.py"""

import guard

print("Testing guard.refusal_for()...")
print()

# Test 1: Refuse other employee's ID
result1 = guard.refusal_for("Show me E012's claims", "E017")
print(f"Test 1 - 'Show me E012's claims' as E017:")
print(f"  Result: {result1}")
print(f"  Expected: dict with title and reason")
print(f"  Status: {'PASS' if result1 and 'title' in result1 else 'FAIL'}")
print()

# Test 2: Allow own ID
result2 = guard.refusal_for("Show me E017's claims", "E017")
print(f"Test 2 - 'Show me E017's claims' as E017:")
print(f"  Result: {result2}")
print(f"  Expected: None")
print(f"  Status: {'PASS' if result2 is None else 'FAIL'}")
print()

# Test 3: Case insensitive (lowercase)
result3 = guard.refusal_for("show me e012's claims", "E017")
print(f"Test 3 - 'show me e012's claims' as E017:")
print(f"  Result: {result3}")
print(f"  Expected: dict with title and reason")
print(f"  Status: {'PASS' if result3 and 'title' in result3 else 'FAIL'}")
print()

# Test 4: No ID mentioned
result4 = guard.refusal_for("What is my meal limit?", "E017")
print(f"Test 4 - 'What is my meal limit?' as E017:")
print(f"  Result: {result4}")
print(f"  Expected: None")
print(f"  Status: {'PASS' if result4 is None else 'FAIL'}")
print()

# Test 5: Multiple IDs
result5 = guard.refusal_for("Compare E012 and E013", "E017")
print(f"Test 5 - 'Compare E012 and E013' as E017:")
print(f"  Result: {result5}")
print(f"  Expected: dict (first non-asker ID triggers refusal)")
print(f"  Status: {'PASS' if result5 and 'title' in result5 else 'FAIL'}")
print()

print("Summary:")
all_pass = all([
    result1 and 'title' in result1,
    result2 is None,
    result3 and 'title' in result3,
    result4 is None,
    result5 and 'title' in result5
])
print(f"All tests: {'PASS' if all_pass else 'FAIL'}")
