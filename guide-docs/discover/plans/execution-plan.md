# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini()` function (currently raises `NotImplementedError`).

**Why:** This is the only deliverable for Module 1. All other files are given and working.

**Order:** This is the single file change.

## Tests to Write

No new test files will be created. The locked test file `tests/test_module1.py` already contains all necessary tests:
- `test_it_returns_the_answer` - verifies reply text is returned
- `test_it_returns_the_real_token_counts` - verifies token counts match response
- `test_it_sends_the_question_and_the_instruction` - verifies correct parameters sent
- `test_it_reports_how_long_the_call_took` - verifies duration is reported
- `test_a_failure_is_retried` - verifies retry on failure
- `test_it_gives_up_after_three_attempts` - verifies 3 attempts max
- `test_live_gemini_answers` - manual test with real API (skipped by default)

## Tests to Run

After implementing `call_gemini()`:

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests must pass (live test skipped)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with real token counts > 0
3. **Full validation:** `uv run check.py` - all 7 checks must pass

## What We Will Not Do

- **Not modifying locked files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain unchanged
- **Not adding features beyond scope:** No conversation history (that's Module 3), no image handling (not in this module), no additional retry strategies
- **Not creating new test files:** The existing tests are complete
- **Not changing library versions:** `pyproject.toml` stays as given
- **Not modifying the `@traceable` decorator:** It stays exactly as provided

## Implementation Approach

The implementation will:
1. Create a Gemini client with the API key from environment
2. Wrap the actual API call in a helper function decorated with `@retry` from tenacity
3. Track total duration from start to finish using `time.time()`
4. Call the helper function (which retries automatically on any exception)
5. Extract text, token counts from the response
6. Return the dict with reply, usage_metadata, and duration
7. If all retries fail, catch the final exception and raise `GeminiAPIError` with the error message

This is a single unit of work: one function implementation in one file.
