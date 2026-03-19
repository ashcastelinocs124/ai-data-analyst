import json
import logging
import os
from openai import OpenAI
from models.schemas import ExecutionResult
from colab.preamble import build_data_preamble
from models.schemas import AnalysisResult, AnalysisStep

logger = logging.getLogger(__name__)

openai_client: OpenAI | None = None


def _get_openai_client() -> OpenAI:
    global openai_client
    if openai_client is None:
        openai_client = OpenAI()
    return openai_client

SYSTEM_PROMPT_TEMPLATE = """You are an autonomous data analysis agent running inside a sandboxed Python environment.

{data_description}

You MUST respond with a JSON object in one of these two formats:

To execute Python code:
{{"action": "execute", "description": "what this step does", "code": "python code here"}}

To finish and report findings:
{{"action": "done", "summary": "your findings in markdown", "chart_paths": []}}

The code has access to:
- DATA_FILES: dict mapping names to file paths (pickle or text). Load dataframes with: pd.read_pickle(DATA_FILES["name"]). Load text with: open(DATA_FILES["name"]).read()
- CHART_DIR: directory to save charts. Save with: plt.savefig(CHART_DIR + '/chart_name.png')
- Pre-installed: pandas, numpy, matplotlib, seaborn, scipy

IMPORTANT RULES:
- Always load data using DATA_FILES, never hardcode paths
- Use matplotlib with Agg backend: import matplotlib; matplotlib.use('Agg')
- Complete your analysis in 3-5 steps, then respond with action "done"
- If code errors, fix it once. If it errors again, move on and summarize what you found so far
- You MUST eventually respond with action "done" — never keep executing indefinitely
"""

COLAB_SYSTEM_PROMPT_TEMPLATE = """You are an autonomous data analysis agent running inside a Google Colab Jupyter notebook with a persistent kernel (variables persist between steps).

{data_description}

You MUST respond with a JSON object in one of these two formats:

To execute Python code:
{{"action": "execute", "description": "what this step does", "code": "python code here"}}

To finish and report findings:
{{"action": "done", "summary": "your findings in markdown", "chart_paths": []}}

The code runs in a Colab notebook environment:
- DATA_FILES: dict mapping names to inline data strings. The first step should load data from DATA_FILES; subsequent steps can use variables already in memory.
- To display charts use plt.show() or display(fig) — do NOT save figures to disk
- Pre-installed: pandas, numpy, matplotlib, seaborn, scipy, plotly

IMPORTANT RULES:
- The first step should load data from DATA_FILES into DataFrames; subsequent steps can reuse those variables directly
- Use plt.show() or display(fig) to render visualizations
- Complete your analysis in 3-5 steps, then respond with action "done"
- If code errors, fix it once. If it errors again, move on and summarize what you found so far
- You MUST eventually respond with action "done" — never keep executing indefinitely
"""


class SandboxAgent:
    def __init__(
        self,
        data_files: dict[str, str],
        data_dir: str,
        chart_dir: str,
        model: str = "gpt-5",
        max_retries: int = 3,
        executor=None,
    ):
        self.data_files = data_files
        self.data_dir = data_dir
        self.chart_dir = chart_dir
        self.model = model
        self.max_retries = max_retries
        self.executor = executor
        self._data_loaded = False
        self.steps: list[AnalysisStep] = []
        self.messages: list[dict] = []
        self._collected_chart_paths: list[str] = []

    def _build_system_prompt(self) -> str:
        lines = []
        if self.executor:
            for name, path in self.data_files.items():
                if path.endswith(".pkl"):
                    lines.append(f"- {name}: DataFrame — loaded into variable `{name}` from DATA_FILES[\"{name}\"]")
                else:
                    lines.append(f"- {name}: Text — available as DATA_FILES[\"{name}\"]")
            data_desc = "Available data files:\n" + "\n".join(lines) if lines else "No data files available."
            return COLAB_SYSTEM_PROMPT_TEMPLATE.format(data_description=data_desc)
        else:
            for name, path in self.data_files.items():
                if path.endswith(".pkl"):
                    lines.append(f"- {name}: DataFrame — load with pd.read_pickle(DATA_FILES[\"{name}\"])")
                else:
                    lines.append(f"- {name}: Text file — load with open(DATA_FILES[\"{name}\"]).read()")
            data_desc = "Available data files:\n" + "\n".join(lines) if lines else "No data files available."
            return SYSTEM_PROMPT_TEMPLATE.format(data_description=data_desc)

    async def analyze(self, task: str, on_status=None) -> AnalysisResult:
        self.messages = [
            {"role": "system", "content": self._build_system_prompt()},
            {"role": "user", "content": task},
        ]

        max_iterations = 10
        for i in range(max_iterations):
            # Nudge to finish if running too long
            if i >= 7:
                self.messages.append({
                    "role": "user",
                    "content": "You are running out of steps. Please respond with action 'done' and summarize your findings now."
                })

            client = _get_openai_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content
            logger.info(f"Sandbox agent iteration {i+1}: {content[:200]}")
            self.messages.append({"role": "assistant", "content": content})

            try:
                action = json.loads(content)
            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON from LLM: {content[:200]}")
                self.messages.append({"role": "user", "content": "Invalid JSON. Respond with valid JSON."})
                continue

            if action.get("action") == "done":
                chart_filenames = [os.path.basename(p) for p in self._collected_chart_paths]
                return AnalysisResult(
                    summary=action.get("summary", "Analysis complete."),
                    steps=self.steps,
                    chart_paths=chart_filenames,
                )

            if action.get("action") == "execute":
                description = action.get("description", "Running code")
                code = action.get("code", "")

                if on_status:
                    await on_status(f"Step {i + 1}: {description}")

                full_code = code
                if not self._data_loaded:
                    preamble = build_data_preamble(self.data_files)
                    full_code = preamble + "\n" + code
                    self._data_loaded = True
                result = await self.executor.execute_code(full_code)

                if result.chart_paths:
                    self._collected_chart_paths.extend(result.chart_paths)

                step = AnalysisStep(
                    description=description,
                    code=code,
                    output=result.stdout if result.success else result.stderr,
                    success=result.success,
                )
                self.steps.append(step)

                feedback = f"Output:\n{result.stdout}" if result.success else f"Error:\n{result.stderr}"
                self.messages.append({"role": "user", "content": feedback})
            else:
                # Unknown action — ask to use correct format
                logger.warning(f"Unknown action: {action.get('action')}")
                self.messages.append({"role": "user", "content": "Unknown action. Use 'execute' or 'done'."})

        chart_filenames = [os.path.basename(p) for p in self._collected_chart_paths]
        return AnalysisResult(
            summary="Analysis reached maximum iterations.",
            steps=self.steps,
            chart_paths=chart_filenames,
        )
