# Module 2 Requirements: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must find relevant handbook rules, give them to Gemini as context, and show only real rule IDs as sources so the finance team can verify every answer.

## Functional Requirements

### FR1: Parse handbook into rules
**What:** Split the Finance handbook into 12 separate rules, each with its ID, title, text, and full content for embedding.

**How:** Use the given `RULE_ID_PATTERN` regex to find each rule heading (e.g., "### **FIN-001 Meals**"). Extract the rule ID and title from the heading. The rule's text runs from after the heading to the start of the next heading, with leading and trailing whitespace trimmed.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass. `uv run build_index.py` ends with "Rules indexed: 12".

### FR2: Find relevant passages by semantic similarity
**What:** Given a question, return the 5 closest handbook passages using vector embeddings and cosine similarity.

**How:** Convert the question to a vector using `embed_question()`. Query the ChromaDB collection using `open_collection()`. Return the top 5 passages, best match first, each with rule_id, title, text, source (from metadata), and score. The score is 1 minus the cosine distance, clamped to [0, 1].

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass. `test_live_the_meal_question_finds_fin_001()` finds FIN-001 in the top 3 results for "What is my meal limit?".

### FR3: Filter citations to real rule IDs only
**What:** Extract rule IDs that Gemini mentions in its reply, keeping only IDs that the search actually found.

**How:** Use the `RULE_ID` regex pattern to find all rule IDs in the reply. Filter to only IDs present in the passages list. Return them in the order the reply first mentions them, with no duplicates.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` passes. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms FIN-099 (a hallucinated ID) doesn't appear in citations. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might invent rule IDs like FIN-099 that don't exist in the handbook.

**Prevention:** `found_rule_ids()` acts as a filter, checking every ID the reply mentions against the passages the search returned. If an ID wasn't in the search results, it's dropped from the citations list.

**Enforcement:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks that a fake ID (FIN-099) doesn't reach the citations, even when Gemini mentions it.

### G2: Preserve rule boundaries
**Risk:** One rule might swallow text from the next rule if boundaries are wrong.

**Prevention:** Each rule's text stops exactly at the start of the next heading (the next line matching `### **[A-Z]+-\d{3}`). This ensures FIN-001's text doesn't include FIN-003's content.

**Enforcement:** The test `test_each_rule_has_its_id_title_and_text()` verifies that "FIN-003" does not appear in the text of FIN-001.

### G3: Score accuracy
**Risk:** Chroma might return unusual distances due to floating point arithmetic.

**Prevention:** Clamp the score calculation `max(0, min(1, 1 - distance))` to guarantee scores stay in [0, 1].

**Enforcement:** The test `test_passages_are_best_first_with_all_their_fields()` asserts `0.0 <= s <= 1.0` for all scores.

## How Each Requirement is Tested

| Requirement | Test Method | Pass Criteria |
|-------------|-------------|---------------|
| FR1: Parse rules | Automated unit tests | 12 rules extracted, each with correct ID, title, and text boundaries |
| FR2: Semantic search | Automated unit tests with fake embedder | Closest passage comes first, scores in [0,1], all fields present |
| FR3: Filter citations | Automated unit tests + CLI integration test | Fake IDs dropped, real IDs kept in mention order |
| G1: No hallucinations | Integration test with mocked Gemini | FIN-099 (invented) never appears in citations |
| G2: Rule boundaries | Unit test | FIN-001 text doesn't contain "FIN-003" |
| G3: Score range | Unit test | All scores satisfy 0 ≤ score ≤ 1 |

All tests in `tests/test_module2.py` must pass. Manual verification through `uv run ask.py` confirms end-to-end behavior: real rule IDs cited, fake rule IDs dropped.
