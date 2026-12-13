# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only authentic sources - rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Split the handbook text into individual rules, each with its rule ID (e.g., FIN-001), title (e.g., "Meals"), content text, and a combined full_content for embedding.

**Why:** Each rule becomes one passage in the vector database, so a search can find specific rules rather than mixing unrelated topics.

**How it works:** Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Extract the rule ID and title from each heading. The text is everything from the end of that heading to the start of the next heading (or end of file), with whitespace trimmed. The `full_content` field combines them as `"{rule_id} {title}\n\n{text}"` for embedding.

**Test:** The saved handbook splits into exactly 12 rules. Rule FIN-001 has title "Meals", its text includes "2,500" (the Grade 3 limit), and its text does not include "FIN-003" (the next rule's ID), proving the boundary is correct.

---

### FR2: Find the closest handbook passages to a question
**What:** Given a question, return the TOP_K (5) most relevant handbook rules, ranked best-first, each with its metadata and a similarity score from 0 to 1.

**Why:** Retrieval-augmented generation needs the most relevant context. Scoring lets the desk show confidence and filter weak matches.

**How it works:** 
1. Turn the question into an embedding vector using `embed_question()` (Gemini with task type RETRIEVAL_QUERY)
2. Open the Chroma collection using `open_collection()`
3. Query the collection with that vector to get the TOP_K closest passages by cosine similarity
4. For each result, calculate score = 1 - distance, clamped to [0, 1]
5. Return a list of dicts with rule_id, title, text, source (from metadata), and score

**Test:** With a fake embedder that points at FIN-003, the search returns FIN-003 first with a score above 0.99. All results are sorted best-first, all scores are in [0, 1], and the count is at most TOP_K.

---

### FR3: Filter reply citations to only real rule IDs
**What:** Extract the rule IDs mentioned in Gemini's reply, keeping only those that appear in the passages the search actually found, in the order the reply first names them.

**Why:** This is the guardrail that prevents hallucinated sources. If Gemini invents FIN-099, it won't be shown to the user as a citation.

**How it works:**
1. Find all rule IDs in the reply using the RULE_ID pattern (uppercase letters, hyphen, three digits, at word boundaries)
2. Build a set of rule IDs from the passages list for fast lookup
3. Keep only IDs that appear in both, preserving the order from the reply and removing duplicates
4. Return the filtered list

**Test:** When the search finds FIN-001 and FIN-011, but the reply mentions "FIN-001" and "FIN-099", only FIN-001 is returned. The made-up FIN-099 is filtered out, so it never appears as a source on the page.

## Guardrails

### G1: No hallucinated sources
**Rule:** A rule ID that the search didn't find must never appear in the citations list, even if Gemini names it in the reply.

**Enforcement:** The `found_rule_ids()` function checks every ID against the passages list. Only IDs present in that list are returned. The handler then builds citations only from this filtered list.

**Test:** Ask "What does rule FIN-099 say?" The reply may mention FIN-099, but the citations list is empty because the search never found it.

---

### G2: Accurate rule boundaries
**Rule:** When splitting the handbook, each rule's text must contain only its own content, not the following rule's content.

**Enforcement:** The `split_into_rules()` function uses the regex to find heading positions, then extracts text up to (but not including) the next heading.

**Test:** Rule FIN-001's text contains its meal limits but does not contain "FIN-003" (the next rule's ID), proving the boundary is correct.

---

### G3: Score represents true similarity
**Rule:** The search score must reflect how close the passage is to the question, from 0 (unrelated) to 1 (identical meaning).

**Enforcement:** Calculate score as 1 minus the cosine distance from Chroma, clamped to [0, 1]. Cosine distance for normalized vectors ranges from 0 (same direction) to 2 (opposite), so 1 - distance maps this to [1, -1], and clamping ensures [0, 1].

**Test:** The fake embedder creates a question vector almost identical to FIN-003's vector. The resulting score is above 0.99, confirming the calculation is correct.

## Out of Scope

- Changing the embedding model or the download/cleaning logic (given and locked)
- Modifying how handler.py uses the search results (already implemented)
- Creating additional tests beyond the locked test file (optional, not required)
- Improving search with re-ranking, filtering by score threshold, or query expansion (future enhancements)
