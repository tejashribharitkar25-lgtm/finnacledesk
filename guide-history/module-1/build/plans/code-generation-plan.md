# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define a helper function `_make_gemini_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Apply tenacity's `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] This helper creates the Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] It calls `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] The helper returns the raw response object from Gemini

**Why separate helper:** The `@retry` decorator needs to wrap just the API call, while the outer function tracks total duration and formats the response.

### Step 2: Track total duration
- [x] In `call_gemini()`, record start time with `start_time = time.time()`
- [x] This happens before calling the helper function

**Why:** Duration must include all retry attempts and waits, so we start timing before the first attempt.

### Step 3: Call the helper with retry logic
- [x] Wrap the helper call in a try/except block
- [x] Call `response = _make_gemini_call(message_text, system_instruction)`
- [x] If this succeeds, the helper returns Gemini's response
- [x] If all 3 attempts fail, tenacity raises the last exception, which we catch

**Why try/except:** We need to catch the final exception after all retries are exhausted and convert it to `GeminiAPIError`.

### Step 4: Handle retry exhaustion
- [x] In the except block, catch `Exception as e` (tenacity raises the original exception after retries fail)
- [x] Raise `GeminiAPIError` with a message that includes the original error: `f"Gemini API failed after 3 attempts: {e}"`

**Why include the error:** Your answer to Question 2 was B (include the specific error from the last attempt), which helps with debugging.

### Step 5: Extract response data
- [x] After successful call, extract text: `reply_text = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Read token counts directly from `response.usage_metadata` (never estimate or invent them):
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`

**Why read directly:** LangSmith calculates cost from these exact numbers, so they must come straight from Gemini's response, never estimated or made up.

### Step 6: Build and return the result dict
- [x] Create the return dictionary with three keys:
  - `"reply"`: the extracted text
  - `"usage_metadata"`: dict with `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`
  - `"duration"`: the calculated duration in seconds
- [x] Return this dict

**Why this structure:** The `@traceable` decorator and `handler.py` both expect this exact structure.

## Verification After Implementation

After writing the code, verify:
1. The `@traceable` line above `call_gemini()` remains unchanged
2. Only the body of `call_gemini()` changed (the function signature and docstring stay the same)
3. No logging or printing of the API key
4. Run `uv run pytest tests/test_module1.py` to verify all tests pass
