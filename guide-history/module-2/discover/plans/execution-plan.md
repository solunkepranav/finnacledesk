# Execution Plan: Module 2 RAG Implementation

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the handbook text
- For each match, extract rule_id (group 1) and title (group 2)
- Determine text boundaries: from end of current heading to start of next heading (or end of text for the last rule)
- Strip leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why:** This parses the markdown handbook into structured passages that can be embedded and searched.

### 2. `handbook_search.py` - `search()` function
**Current state:** Raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results: ids, distances, metadatas from the query response
- Build passage dicts with metadata fields plus score = `max(0, min(1, 1 - distance))`
- Return list of passages, already ordered best-first by ChromaDB

**Why:** This finds the handbook rules most relevant to the question using semantic similarity.

### 3. `handbook_search.py` - `found_rule_ids()` function
**Current state:** Raises `NotImplementedError`

**Changes:**
- Extract all rule IDs mentioned in the reply using `RULE_ID.findall(reply)`
- Build a set of rule IDs from the passages list for fast lookup
- Iterate through the found IDs, keeping only those in the passages set
- Use a set or dict to track which IDs we've already added (preserve first-mention order, no duplicates)
- Return the filtered, ordered list

**Why:** This prevents hallucinated rule IDs from appearing as sources in the UI.

## Files NOT Changed

The following are given and remain untouched:
- `build_index.py`: Everything except `split_into_rules()` - download, clean, embed, store logic
- `handbook_search.py`: `open_collection()`, `embed_question()`, constants
- `handler.py`: Message handling, Gemini calls, citation assembly
- `main.py`: FastAPI routes
- `ui/`: Web interface
- `tests/test_module2.py`: Locked test file
- All other project files

## Test Strategy

**Unit tests (automated):**
1. Run `uv run pytest tests/test_module2.py` - all 6 tests must pass
   - Tests use fake embedder and throwaway collection (no API key needed)
   - Live test is skipped unless `RUN_LIVE=1` is set

**Integration test (build index):**
2. Run `uv run build_index.py` - should end with "Rules indexed: 12"
   - Uses real Gemini API to embed passages
   - Creates ChromaDB collection in `chroma_data/`

**End-to-end tests (CLI):**
3. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show NO citation for FIN-099

**System validation:**
5. `uv run check.py` - all checks must pass

## What We Will NOT Do

- Change the embedding model or task types (already correctly set to RETRIEVAL_DOCUMENT/RETRIEVAL_QUERY)
- Modify the ChromaDB distance metric (already set to cosine)
- Change the number of results returned (TOP_K = 5 is appropriate)
- Add caching or optimization (keep it simple for the learning module)
- Modify the given test file or any handler logic
- Add new dependencies (everything needed is already installed)

## Work Units

This is one unit of work with three connected functions:
1. Parse → 2. Search → 3. Filter

They work together as a pipeline: the handbook is parsed once during indexing, then each question triggers a search, and the results are filtered before showing to the user.
