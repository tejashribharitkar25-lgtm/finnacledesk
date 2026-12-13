# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate start position: end of the current match (after the heading line)
- [x] Calculate end position: start of the next match, or len(text) for the last rule
- [x] Extract text slice from start to end position
- [x] Strip whitespace from the text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the results list

**Test checkpoint:** Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` and `test_each_rule_has_its_id_title_and_text` - should pass.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the embedding vector (list of floats)
- [x] Call `open_collection()` to get the ChromaDB collection object
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from the query response (Chroma returns dicts with 'ids', 'distances', 'metadatas')
- [x] Handle the nested list structure: Chroma returns `[[id1, id2, ...]]` for single query
- [x] For each result at index i, build a passage dict:
  - Get rule_id from ids[0][i]
  - Get distance from distances[0][i]
  - Calculate score = max(0, min(1, 1 - distance))
  - Get metadata from metadatas[0][i] (contains rule_id, title, text, source)
  - Combine into dict with rule_id, title, text, source, score
- [x] Return the list of passage dicts (already sorted best-first by Chroma)

**Test checkpoint:** Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` and `test_passages_are_best_first_with_all_their_fields` - should pass.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Find all rule IDs in the reply using `RULE_ID.findall(reply)`
- [x] Build a set of rule_ids from passages: `{p["rule_id"] for p in passages}`
- [x] Initialize empty result list and empty seen set
- [x] For each rule_id found in the reply (in order):
  - If rule_id is in the passages set AND not in seen set:
    - Add rule_id to result list
    - Add rule_id to seen set (to avoid duplicates)
- [x] Return the result list

**Test checkpoint:** Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v` and `test_a_made_up_rule_is_never_shown_as_a_source` - should pass.

---

## Step 4: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py -v` to verify all tests pass (except live test skipped)

---

## Step 5: Build the handbook index
- [x] Run `uv run build_index.py` to create the ChromaDB index
- [x] Verify it ends with "Rules indexed: 12"

---

## Step 6: Test end-to-end with real queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001 and citations list shows only rules mentioned in reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (the made-up rule is filtered out)

---

## Step 7: Run validation checks
- [x] Run `uv run check.py` to verify all system checks pass

---

## Notes

- Each step has a test checkpoint so we can catch errors early
- Steps 1-3 implement the three functions in dependency order
- Step 4 verifies all unit tests with the fake index
- Step 5 builds the real index (requires Gemini API key)
- Steps 6-7 test the full RAG pipeline end-to-end
