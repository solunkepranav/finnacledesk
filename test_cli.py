"""Test script to verify CLI functionality without console encoding issues."""

import json
import handler

# Test 1: Real rule citation
print("Test 1: Real rule citation")
print("=" * 60)
message1 = {
    "text": "What is my meal limit?",
    "history": [],
    "image": None,
    "image_mime": None
}
asker1 = {
    "employee_id": "E012",
    "name": "Rohan Gupta"
}

response1 = handler.handle(message1, asker1)
print(f"Reply contains text: {len(response1['reply'])} chars")
print(f"Citations: {[c['id'] for c in response1.get('citations', [])]}")
print(f"Confidence: {response1.get('confidence', {})}")
print()

# Check FIN-001 is cited
citations = response1.get('citations', [])
cited_ids = [c['id'] for c in citations]
assert 'FIN-001' in cited_ids, f"Expected FIN-001 in citations, got: {cited_ids}"
print("[PASS] FIN-001 is cited")
print()

# Test 2: Fake rule rejection
print("Test 2: Fake rule (FIN-099) rejection")
print("=" * 60)
message2 = {
    "text": "What does rule FIN-099 say?",
    "history": [],
    "image": None,
    "image_mime": None
}
asker2 = {
    "employee_id": "E012",
    "name": "Rohan Gupta"
}

response2 = handler.handle(message2, asker2)
print(f"Reply contains text: {len(response2['reply'])} chars")
print(f"Citations: {[c['id'] for c in response2.get('citations', [])]}")
print(f"Confidence: {response2.get('confidence', {})}")
print()

# Check FIN-099 is NOT cited
citations2 = response2.get('citations', [])
cited_ids2 = [c['id'] for c in citations2]
assert 'FIN-099' not in cited_ids2, f"FIN-099 should not be cited, got: {cited_ids2}"
print("[PASS] FIN-099 is not cited (correctly rejected)")
print()

print("=" * 60)
print("All CLI tests passed!")
print("=" * 60)
