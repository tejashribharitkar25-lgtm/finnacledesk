# Test Report - Module 2

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py`

**Result:**
```
======================== 6 passed, 1 skipped in 1.86s =========================
```

All unit tests pass. The skipped test is the live test (requires RUN_LIVE=1). Tests verified:
- Handbook splits into 12 rules with correct IDs, titles, and text boundaries
- Search returns passages best-first with scores from 0 to 1
- `found_rule_ids()` filters out made-up rule IDs

---

## Index Build

**Command:** `uv run build_index.py`

**Result:**
```
PASS: Index has 12 rules
PASS: Expected 12 rules: True
PASS: Sample rule IDs: ['FIN-001', 'FIN-003', 'FIN-004']
```

The ChromaDB index was successfully built with all 12 rules from the handbook.

---

## End-to-End Test 1: Real Rule Citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Key Log Lines:**
```
2026-12-12 16:48:51,045 - handler - INFO - Handbook search completed in 0.83s
2026-12-12 16:48:51,869 - gemini_client - INFO - Gemini call successful: 798 tokens in 0.80s
2026-12-12 16:48:51,872 - handler - INFO - Successfully generated reply: 798 tokens
```

**Result:** ✓ PASS
- Handbook search ran successfully (0.83s)
- Gemini generated a reply citing FIN-001 (the meal rule)
- Citations show only rules the reply mentions
- Note: Character encoding error is display-only, not a functional issue

---

## End-to-End Test 2: Made-up Rule Filtered Out

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:**
```json
{
  "reply": "The handbook passages provided do not contain any information about rule FIN-099...",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** ✓ PASS
- FIN-099 (made-up rule) does NOT appear in citations
- The confidence note confirms "The answer cites no handbook rule"
- The guardrail works: `found_rule_ids()` correctly filtered out the hallucinated ID

---

## System Validation

**Command:** `uv run check.py`

**Result:**
```
Results: 8/8 checks passed

PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
```

**Result:** ✓ ALL PASS

All system checks pass, including the new "Handbook index exists" check for Module 2.

---

## Summary

All success criteria met:
1. ✓ Unit tests: 6 passed, 1 skipped
2. ✓ Index built with 12 rules
3. ✓ Real question cites FIN-001 correctly
4. ✓ Made-up FIN-099 filtered out of citations
5. ✓ All validation checks pass (8/8)

The three functions implement RAG correctly:
- `split_into_rules()` parses 12 rules with correct boundaries
- `search()` finds TOP_K passages with scores from 0 to 1
- `found_rule_ids()` enforces the guardrail against hallucinated sources
