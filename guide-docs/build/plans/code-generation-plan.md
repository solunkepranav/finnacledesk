# Code Generation Plan: Module 2 RAG Implementation

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] Convert matches to a list to access them by index
- [x] For each match at index i:
  - [x] Extract rule_id from match.group(1)
  - [x] Extract title from match.group(2)
  - [x] Find text start position: match.end() (end of the heading line)
  - [x] Find text end position: start of next match (i+1) if it exists, else end of text
  - [x] Extract text slice and strip whitespace with `.strip()`
  - [x] Build full_content as f"{rule_id} {title}\n\n{text}"
  - [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

**Why each part:** 
- `finditer()` gives us both the matched text and position info we need for slicing
- Converting to list lets us look ahead to find where the next rule starts
- `match.end()` skips past the heading itself to get just the rule's body text
- Stripping whitespace removes blank lines before/after each rule
- full_content format matches what the embedding expects

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding (a list of floats)
- [x] Call `open_collection()` to get the ChromaDB collection object
- [x] Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to search
- [x] Extract from query result: `ids`, `distances`, `metadatas` (each is a list of lists)
- [x] Build results list by iterating with `zip(ids[0], distances[0], metadatas[0])`:
  - [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
  - [x] Create passage dict with rule_id, title, text, source (from metadata) and score
  - [x] Append to results list
- [x] Return the results list (already sorted best-first by ChromaDB)

**Why each part:**
- ChromaDB's query returns nested lists (batch results), so we access [0] for our single query
- The score formula `1 - distance` converts cosine distance to similarity (lower distance = higher score)
- Clamping with `max(0, min(1, ...))` ensures scores stay in valid [0,1] range
- ChromaDB returns results sorted by distance ascending, which means best matches first

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID strings from the reply
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Create empty result list and a set to track seen IDs
- [x] Iterate through the found IDs in order:
  - [x] If ID is in passages set AND not in seen set:
    - [x] Add ID to result list
    - [x] Add ID to seen set
- [x] Return the result list

**Why each part:**
- `findall()` captures all matches in the order they appear in the reply
- Using a set for passages gives O(1) lookup to check if an ID was really found
- The seen set prevents duplicates while preserving first-mention order
- Only IDs present in both the reply AND the passages make it to the result

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 tests pass (live test should be skipped)
- [x] Check test output for any warnings or errors

## Step 5: Build the handbook index
- [x] Execute `uv run build_index.py`
- [x] Verify it completes without errors
- [x] Confirm final line shows "Rules indexed: 12"
- [x] Verify `chroma_data/` directory is created

## Step 6: Run end-to-end CLI tests
- [ ] Test real rule citation: `uv run ask.py "What is my meal limit?" --as E012`
  - [ ] Verify reply mentions FIN-001
  - [ ] Verify citations array includes FIN-001
  - [ ] Verify no hallucinated IDs in citations
- [ ] Test fake rule rejection: `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - [ ] Verify FIN-099 does NOT appear in citations array
  - [ ] Verify reply indicates rule not found or handbook doesn't cover it

## Step 7: Run system validation
- [ ] Execute `uv run check.py`
- [ ] Verify all 8 checks pass
- [ ] Pay special attention to "Handbook Index (Module 2)" check

## Step 8: Test through web interface
- [ ] Send test message via POST /api/chat using TestClient in a Python REPL or test script
- [ ] Verify response includes citations array when handbook is searched
- [ ] Verify confidence level is set appropriately

## Notes
- Each checkbox will be ticked as that step is completed
- If any test fails, debug and fix before proceeding to the next step
- The workflow is linear: later steps depend on earlier ones working
