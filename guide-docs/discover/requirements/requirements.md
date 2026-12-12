# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini()` to send one message to Google's Gemini model and return its answer with accurate token counts and timing. The function must handle temporary failures gracefully by retrying, ensuring FinnacleDesk remains reliable even when Gemini is overloaded.

## Functional Requirements

### FR1: Send message to Gemini with system instruction
The function receives a user's message text and a system instruction. It creates a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then calls `generate_content()` with the model name `gemini-3.5-flash-lite`, the message as contents, and the system instruction in the config.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return Gemini's answer text
The function extracts the text from Gemini's response and returns it in a dict under the key `reply`. If the response has no text (empty or None), return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's text.

### FR3: Return real token counts
The function reads three token counts from the response's `usage_metadata`: `prompt_token_count`, `candidates_token_count`, and `total_token_count`. These are returned in a dict under `usage_metadata` with keys `input_tokens`, `output_tokens`, and `total_tokens`. These numbers come directly from Gemini's response, never estimated or invented, because LangSmith calculates cost from them.

**Test:** `test_it_returns_the_real_token_counts` asserts the exact token values match what Gemini returned.

### FR4: Return call duration including retries
The function measures the total time taken, from the start of the first attempt to the end of the successful call, including all retry waits. This duration in seconds (as a float) is returned under the key `duration`.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry on failure, up to 3 attempts total
If the call to Gemini raises any exception, the function retries. It makes at most 3 attempts in total, waiting a little longer between each try (using exponential backoff: 1 second minimum, 4 seconds maximum, multiplier of 1). This is implemented with tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.

**Test:** `test_a_failure_is_retried` confirms a single failure is followed by a successful retry. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before giving up.

### FR6: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, the function raises `GeminiAPIError` with a message that includes the specific error from the last attempt, so debugging is easier.

**Test:** `test_it_gives_up_after_three_attempts` expects `GeminiAPIError` to be raised.

## Guardrails

### G1: API key never leaves the environment
The `GEMINI_API_KEY` is read from `.env` via `os.getenv()`. The key must never be printed to logs, written to any file, or included in error messages. This prevents accidental exposure in version control or log files.

**How enforced:** The code uses `os.getenv("GEMINI_API_KEY")` only when creating the client. No logging, printing, or string formatting includes the key.

**Test:** At Finish stage, the key check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing.

### G2: LangSmith tracing remains intact
The `@traceable` decorator above `call_gemini()` must not be modified or removed. This decorator sends trace data to LangSmith, including the token counts and cost, which is essential for monitoring production usage.

**How enforced:** The existing `@traceable` line in `gemini_client.py` is left unchanged. The function's return dict includes `usage_metadata` with the exact structure LangSmith expects.

**Test:** Manual inspection before commit confirms the `@traceable` line is unchanged.

### G3: Locked files remain unchanged
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) and the locked test file `tests/test_module1.py` must not be modified. Only `gemini_client.py` changes (specifically the body of `call_gemini()`).

**How enforced:** No edits are made to these files.

**Test:** Visual inspection and git diff before staging confirm only `gemini_client.py` changed.
