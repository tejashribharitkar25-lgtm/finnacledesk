# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` function

**Current state:** The function raises `NotImplementedError`. The rest of the file (download, clean, embed, store) is complete and working.

**What changes:**
- Implement `split_into_rules(text)` to parse the cleaned handbook text
- Use `RULE_ID_PATTERN` regex to find all rule headings (e.g., `### **FIN-001 Meals**`)
- For each heading, extract rule_id (group 1) and title (group 2)
- Extract text from end of heading to start of next heading (or end of file)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why:** This creates the searchable passages that get embedded and stored in ChromaDB.

---

### 2. `handbook_search.py` - Add `search()` function

**Current state:** The function raises `NotImplementedError`. Helper functions `open_collection()` and `embed_question()` are complete.

**What changes:**
- Implement `search(question)` to find the TOP_K closest passages
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from Chroma's response format (ids, distances, metadatas)
- For each result, calculate score = max(0, min(1, 1 - distance))
- Build a list of dicts with rule_id, title, text, source (from metadata), and score
- Return the list (already sorted best-first by Chroma)

**Why:** This powers the retrieval step of RAG, finding the most relevant handbook rules for the question.

---

### 3. `handbook_search.py` - Add `found_rule_ids()` function

**Current state:** The function raises `NotImplementedError`.

**What changes:**
- Implement `found_rule_ids(reply, passages)` to filter rule IDs
- Use the module-level `RULE_ID` regex to find all rule IDs in the reply text
- Build a set of rule_ids from passages for O(1) lookup
- Keep only IDs that appear in both the reply and the passages set
- Preserve first-mention order from the reply
- Remove duplicates (use a seen set while building the result list)
- Return the filtered list

**Why:** This enforces the guardrail that only real sources are shown, never hallucinated rule IDs.

---

## Tests to Run

### During development
- `uv run pytest tests/test_module2.py -v` - Run all locked tests (the live test will be skipped without RUN_LIVE=1)

### Final verification
1. `uv run pytest tests/test_module2.py` - All tests pass except live test skipped
2. `uv run build_index.py` - Builds index successfully, ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Reply cites FIN-001, citations show only real IDs
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - No citation for FIN-099
5. `uv run check.py` - All checks pass

---

## What We Will NOT Do

- Modify the given parts: download, clean, embed, store logic in `build_index.py`
- Change `open_collection()` or `embed_question()` in `handbook_search.py`
- Alter `handler.py`, `main.py`, or the UI
- Modify the locked test file `tests/test_module2.py`
- Change the ChromaDB version (stays at 1.5.9)
- Add query expansion, re-ranking, or score thresholds (future enhancements)
- Create additional test files (optional, not required for this module)

---

## Order of Work

1. **First:** Implement `split_into_rules()` in `build_index.py`
   - This is independent and can be tested immediately with the handbook splitting test

2. **Second:** Implement `search()` in `handbook_search.py`
   - Depends on having a working index from step 1
   - Can be tested with the fake index fixture

3. **Third:** Implement `found_rule_ids()` in `handbook_search.py`
   - Independent of the other functions, pure text processing
   - Can be tested immediately

4. **Finally:** Build the real index and test end-to-end with ask.py

This order allows us to test each piece as we build it, catching errors early.
