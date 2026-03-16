import json
from openai import OpenAI
from sandbox.executor import execute_code, ExecutionResult
from models.schemas import AnalysisResult, AnalysisStep

openai_client: OpenAI | None = None


def _get_openai_client() -> OpenAI:
    global openai_client
    if openai_client is None:
        openai_client = OpenAI()
    return openai_client

SYSTEM_PROMPT_TEMPLATE = """You are an autonomous data analysis agent running inside a sandboxed Python environment.

You have access to the following dataframes (loaded via pickle):
{data_description}

To analyze data, respond with a JSON object:
{{"action": "execute", "description": "what this step does", "code": "python code here"}}

The code has access to:
- DATA_FILES: dict mapping names to pickle paths. Load with: pd.read_pickle(DATA_FILES["name"])
- CHART_DIR: directory to save charts. Save with: plt.savefig(CHART_DIR + '/chart_name.png')
- Pre-installed: pandas, numpy, matplotlib, seaborn, scipy

When you have gathered enough information, respond with:
{{"action": "done", "summary": "your findings in markdown", "chart_paths": ["list of chart filenames you saved"]}}

Rules:
- Always load dataframes using DATA_FILES, never hardcode paths
- Use matplotlib with Agg backend: matplotlib.use('Agg')
- Save all charts to CHART_DIR
- Be thorough: check data types, missing values, distributions, correlations
- If code errors, read the error and fix it
"""


class SandboxAgent:
    def __init__(
        self,
        data_files: dict[str, str],
        data_dir: str,
        chart_dir: str,
        model: str = "gpt-4o",
        max_retries: int = 3,
    ):
        self.data_files = data_files
        self.data_dir = data_dir
        self.chart_dir = chart_dir
        self.model = model
        self.max_retries = max_retries
        self.steps: list[AnalysisStep] = []
        self.messages: list[dict] = []

    def _build_system_prompt(self) -> str:
        data_desc = "\n".join(
            f"- {name}: load with pd.read_pickle(DATA_FILES[\"{name}\"])"
            for name in self.data_files
        )
        return SYSTEM_PROMPT_TEMPLATE.format(data_description=data_desc)

    async def analyze(self, task: str, on_status=None) -> AnalysisResult:
        self.messages = [
            {"role": "system", "content": self._build_system_prompt()},
            {"role": "user", "content": task},
        ]

        max_iterations = 10
        for i in range(max_iterations):
            client = _get_openai_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content
            self.messages.append({"role": "assistant", "content": content})

            try:
                action = json.loads(content)
            except json.JSONDecodeError:
                self.messages.append({"role": "user", "content": "Invalid JSON. Respond with valid JSON."})
                continue

            if action.get("action") == "done":
                return AnalysisResult(
                    summary=action.get("summary", "Analysis complete."),
                    steps=self.steps,
                    chart_paths=action.get("chart_paths", []),
                )

            if action.get("action") == "execute":
                description = action.get("description", "Running code")
                code = action.get("code", "")

                if on_status:
                    await on_status(f"Step {i + 1}: {description}")

                result = execute_code(
                    code=code,
                    data_dir=self.data_dir,
                    data_files=self.data_files,
                    chart_dir=self.chart_dir,
                )

                step = AnalysisStep(
                    description=description,
                    code=code,
                    output=result.stdout if result.success else result.stderr,
                    success=result.success,
                )
                self.steps.append(step)

                feedback = f"Output:\n{result.stdout}" if result.success else f"Error:\n{result.stderr}"
                self.messages.append({"role": "user", "content": feedback})

        return AnalysisResult(
            summary="Analysis reached maximum iterations.",
            steps=self.steps,
            chart_paths=[],
        )
