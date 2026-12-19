# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, should the text for rule FIN-001 include:

A. Everything from "### **FIN-001 Meals**" down to (but not including) "### **FIN-003 Submission deadline**"  
B. Everything from "### **FIN-001 Meals**" down to the end of the section before any new ###  
C. Only the paragraph immediately after the heading  
D. Other (please describe)

**Recommended: A** - The rule text runs from the end of its heading to the start of the next heading (the next line starting with ###), as stated in the rules.

[Answer]: AA

---

## Question 2: Whitespace in rule text
Should the text field for each rule:

A. Include all leading and trailing whitespace exactly as it appears  
B. Have leading and trailing whitespace removed with `.strip()`  
C. Normalize all internal whitespace to single spaces  
D. Other (please describe)

**Recommended: B** - The task says "with spaces trimmed", which typically means removing leading and trailing whitespace while preserving internal formatting.

[Answer]: BB

---

## Question 3: Score calculation
When converting Chroma's cosine distance to a score, if the distance is somehow negative or greater than 1 (unusual but possible with floating point), should we:

A. Clamp the final score to [0, 1] range using `max(0, min(1, score))`  
B. Trust that Chroma always returns valid distances and don't clamp  
C. Raise an error if the distance is out of range  
D. Other (please describe)

**Recommended: A** - The requirement says "kept between 0 and 1", suggesting we should enforce this constraint.

[Answer]: AA

---

## Question 4: Rule ID extraction in found_rule_ids()
When finding rule IDs mentioned in the reply:

A. Use the given RULE_ID pattern `\b[A-Z]+-\d{3}\b` to find all matches, then filter to only those in the passages  
B. Search for each passage's rule_id as a substring in the reply  
C. Use natural language processing to understand which rules are referenced  
D. Other (please describe)

**Recommended: A** - The task says "plain Python: no AI call" and there's already a RULE_ID regex pattern defined in handbook_search.py.

[Answer]: AA

---

## Question 5: Duplicate rule IDs in reply
If the reply mentions FIN-001 multiple times, should found_rule_ids() return:

A. FIN-001 only once (deduplicated list)  
B. FIN-001 multiple times in the order mentioned  
C. FIN-001 once, at the position of its first mention  
D. Other (please describe)

**Recommended: C** - The requirement says "in the order the reply first names them", suggesting each ID appears once at its first mention position.

[Answer]: CC

---

## Question 6: Empty passages list
If the handbook search finds no passages (empty list), should found_rule_ids() return:

A. An empty list (since no rules were found)  
B. All rule IDs mentioned in the reply regardless  
C. Raise an exception  
D. Other (please describe)

**Recommended: A** - The core requirement is that only IDs the search actually found are returned. If no passages were found, nothing should be returned.

[Answer]: AA

---

## Assumptions

1. **Handbook structure**: The handbook follows a consistent pattern where each rule starts with `### **RULE-ID Title**` as matched by RULE_ID_PATTERN.

2. **12 rules expected**: The saved handbook in `handbook/finance-policy.md` contains exactly 12 rules, as stated in the success criteria.

3. **Chroma collection structure**: The collection created by build_index.py uses cosine distance metric (already set in the given code as `"hnsw:space": "cosine"`).

4. **Thread safety not required**: The functions will be called sequentially from a single thread in the CLI and web interface.

5. **UTF-8 encoding**: All text processing assumes UTF-8 encoding, consistent with the existing codebase.

6. **No empty rules**: Every rule in the handbook has non-empty text content between its heading and the next heading.
