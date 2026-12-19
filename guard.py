"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern: one letter + exactly 3 digits, with word boundaries to avoid false matches
STAFF_ID_PATTERN = re.compile(r'\b([A-Za-z]\d{3})\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Check each found ID against the asker's ID (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            # Found a staff ID that isn't the asker's
            return {
                "title": "Access restricted",
                "reason": "You can only access your own information"
            }
    
    # No non-asker IDs found, or no IDs at all - message is safe
    return None
