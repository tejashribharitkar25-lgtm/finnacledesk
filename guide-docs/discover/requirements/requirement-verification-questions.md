# Requirements Verification Questions - Module 2

## Questions

### 1. Rule text boundaries
When splitting the handbook into rules, should the rule's text include the heading line itself, or only the content that comes after the heading?

**Options:**
- A. Include the heading line in the text field
- B. Only include content after the heading (recommended)
- C. Store it separately but combine for embedding
- D. Other (please describe)

**Recommendation:** B - The docstring says "text runs from the end of its heading", and the test expects `full_content = f"{rule_id} {title}\n\n{text}"`, which suggests the heading is reconstructed, not part of the text.

[Answer]:B

---

### 2. Score clamping
The score is "1 minus the cosine distance that Chroma returns, kept between 0 and 1". Should we clamp negative scores (which could theoretically occur with opposite vectors) to 0?

**Options:**
- A. Yes, clamp to [0, 1] using max(0, min(1, score))
- B. No, trust that cosine distance is always in [0, 2] so the result is always in [-1, 1]
- C. Only clamp to minimum 0, don't clamp maximum
- D. Other (please describe)

**Recommendation:** A - "kept between 0 and 1" suggests we should enforce this range, and clamping is safer than assuming the distance range.

[Answer]:A

---

### 3. Rule ID extraction order in found_rule_ids()
When the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also FIN-001 covers Y."), should we include it once or multiple times in the returned list?

**Options:**
- A. Include each ID only once, at its first mention (recommended)
- B. Include duplicates every time they appear
- C. Include once, but at the last mention
- D. Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them", which implies unique IDs in first-mention order.

[Answer]:A

---

### 4. Case sensitivity in rule ID matching
Should `found_rule_ids()` match rule IDs case-insensitively (e.g., "fin-001" matching "FIN-001")?

**Options:**
- A. Case-sensitive only: "FIN-001" matches, "fin-001" doesn't (recommended)
- B. Case-insensitive: both match
- C. Normalize to uppercase before comparing
- D. Other (please describe)

**Recommendation:** A - The handbook uses uppercase consistently (FIN-001, AUTO-001, etc.), the pattern is `[A-Z]+-\d{3}`, and Gemini should return proper uppercase IDs.

[Answer]:A

---

### 5. Empty or malformed handbook sections
If a rule heading is found but has no content before the next heading (or end of file), should `split_into_rules()` include it with empty text, or skip it?

**Options:**
- A. Include it with empty string for text (recommended)
- B. Skip rules with no content
- C. Raise an error
- D. Other (please describe)

**Recommendation:** A - The handbook should be well-formed, but being defensive is safer. The test expects exactly 12 rules, so the saved handbook is complete.

[Answer]:A

---

### 6. Passage limit in search results
The constant `TOP_K = 5` determines how many passages to return. Should we return exactly TOP_K results, or up to TOP_K (fewer if the collection has fewer rules)?

**Options:**
- A. Return up to TOP_K (fewer if collection is smaller) (recommended)
- B. Always return exactly TOP_K, padding with empty results if needed
- C. Return all results if fewer than TOP_K exist
- D. Other (please describe)

**Recommendation:** A - The test says "len(passages) <= handbook_search.TOP_K", confirming we return up to that many, not exactly that many.

[Answer]:B

---

## Assumptions

1. **Handbook structure is consistent:** Each rule starts with `### **RULE-ID Title**` matching the given `RULE_ID_PATTERN`, and rules appear sequentially without nested sections.

2. **Chroma distance metric:** The collection uses cosine distance (as set up in `build_index.py` with `metadata={"hnsw:space": "cosine"}`), so distances are in the range [0, 2] for normalized vectors.

3. **Rule ID uniqueness:** Each rule ID appears exactly once in the handbook, so there are no duplicate FIN-001 rules to disambiguate.

4. **Gemini's output format:** When Gemini cites rules, it uses the standard format like "FIN-001" or "per FIN-001" - uppercase letters, hyphen, three digits, as a word boundary.

5. **No partial rule references:** We only extract complete rule IDs like "FIN-001", not partial matches like "FIN-" or malformed IDs like "FIN-1".

6. **Search operation is stateless:** Each `search()` call is independent, with no context from previous searches.
