# Learnings

### 2026-03-16 -- Next.js workspace root warning during build
- **What:** Next.js 16.1.6 emits a warning about detecting multiple lockfiles and inferring the workspace root incorrectly (picks up `~/package-lock.json` instead of the frontend's own lockfile).
- **Why it matters:** This warning is harmless for now but could cause issues with Turbopack resolution in the future if a monorepo setup is introduced.
- **Fix/Pattern:** Can be silenced by setting `turbopack.root` in `next.config.ts` if it becomes problematic. For now, safe to ignore.

### 2026-03-16 -- pandas 2.2.0 incompatible with numpy 2.x on Python 3.11
- **What:** `pandas==2.2.0` requires `numpy<2` when running on Python 3.11, conflicting with `numpy==2.1.0`. Bumped to `pandas==2.2.2` which supports numpy 2.x.
- **Why it matters:** pip will refuse to install with a `ResolutionImpossible` error if the original pinned versions are used together on Python 3.11.
- **Fix/Pattern:** Use `pandas>=2.2.2` when pinning `numpy>=2.1.0` on Python 3.11.

### 2026-03-16 -- Python import hook sandbox: blocked modules break allowed libraries
- **What:** A restricted `__import__` hook that blocks modules like `subprocess`, `urllib`, `socket` will also break pandas and matplotlib, which internally import those modules during initialization (e.g., `pandas._config.localization` imports `subprocess`, `pathlib` imports `urllib.parse`).
- **Why it matters:** Naive import blocking makes the sandbox unusable for data science libraries.
- **Fix/Pattern:** Pre-import allowed libraries (pandas, numpy, matplotlib) **before** installing the restricted import hook. Then evict blocked modules from `sys.modules` so user code cannot re-import them, while the allowed libraries retain their direct object references and continue to work.

### 2026-03-16 -- subprocess.run must use sys.executable in venv
- **What:** Using `subprocess.run(["python", script_path])` in a virtualenv will invoke the system Python, not the venv Python. This means packages installed in the venv (pandas, matplotlib) are unavailable to the subprocess.
- **Why it matters:** Tests fail silently with ImportError because the wrong Python interpreter runs.
- **Fix/Pattern:** Always use `sys.executable` instead of `"python"` when spawning Python subprocesses from within a virtualenv.

### 2026-03-16 -- OpenAI client must be lazily initialized for testability
- **What:** `openai_client = OpenAI()` at module level fails at import time if `OPENAI_API_KEY` is not set, which breaks test collection even when the client is mocked.
- **Why it matters:** Tests that only need to exercise non-API logic (init, prompt building) cannot even import the module.
- **Fix/Pattern:** Declare `openai_client: OpenAI | None = None` at module level and use a `_get_openai_client()` lazy initializer. Tests can patch `openai_client` freely since the module imports without side effects.

### 2026-03-17 -- Orchestrator upload tests need stored data
- **What:** Tests for `OrchestratorAgent.handle_upload` must store at least one dataframe in the session via `session_manager.store_dataframe()` before calling `handle_upload`. Otherwise `get_data_files` returns an empty dict and the method returns the early "No data files" response without ever invoking SandboxAgent.
- **Why it matters:** Mocking SandboxAgent alone is insufficient -- the orchestrator's early-return guard runs before the mock is reached.
- **Fix/Pattern:** Always set up realistic session state (stored dataframes) in tests that exercise the full `handle_upload` path.

### 2026-03-17 -- E2E test mocking pattern for OpenAI agentic loops
- **What:** To mock the OpenAI client in E2E tests that go through FastAPI endpoints -> OrchestratorAgent -> SandboxAgent -> execute_code, patch `agents.sandbox_agent.openai_client` (the module-level variable) with a MagicMock. Because the lazy initializer `_get_openai_client()` checks `if openai_client is None`, patching it with a non-None mock causes it to be returned directly without constructing a real OpenAI client.
- **Why it matters:** The E2E test exercises the full stack (HTTP upload, CSV parsing, dataframe pickling, real subprocess code execution, LLM-driven agent loop) while only mocking the external API call. This catches integration issues that unit tests miss.
- **Fix/Pattern:** Use `side_effect` on `mock_openai.chat.completions.create` with alternating execute/done responses. The sandbox executor runs real code in subprocesses (so pickle files must actually exist), while only the LLM calls are mocked. No need to mock WebSocket broadcast -- empty connection lists make it a no-op.

### 2026-03-16 -- Type mismatch between askQuestion return type and page.tsx usage
- **What:** The task spec for page.tsx accessed `result.summary` and `result.chart_paths` on the return value of `askQuestion()`, but `askQuestion` returns `ChatMessage` (which has `content` and `charts`), not `AnalysisResult` (which has `summary` and `chart_paths`).
- **Why it matters:** TypeScript would catch this at build time, causing a build failure. Always verify that field access matches the actual type returned by API client functions.
- **Fix/Pattern:** Changed `result.summary`/`result.chart_paths` to `result.content`/`result.charts` in the `handleAsk` callback. Also changed `err: any` to `err: unknown` with proper `instanceof Error` narrowing for stricter TypeScript hygiene.
