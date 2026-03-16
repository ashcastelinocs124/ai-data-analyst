import os
import sys
import subprocess
import tempfile
import glob as glob_module
from dataclasses import dataclass, field
from sandbox.restrictions import get_preamble


@dataclass
class ExecutionResult:
    success: bool
    stdout: str
    stderr: str
    chart_paths: list[str] = field(default_factory=list)


def execute_code(
    code: str,
    data_dir: str | None,
    data_files: dict[str, str] | None = None,
    chart_dir: str | None = None,
    timeout: int = 30,
) -> ExecutionResult:
    if chart_dir is None:
        chart_dir = tempfile.mkdtemp()

    preamble = get_preamble()
    data_files_str = repr(data_files or {})
    full_code = f"""{preamble}

DATA_FILES = {data_files_str}
CHART_DIR = {repr(chart_dir)}

{code}
"""

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(full_code)
        script_path = f.name

    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=data_dir or tempfile.gettempdir(),
        )
        charts = glob_module.glob(os.path.join(chart_dir, "*.png"))
        return ExecutionResult(
            success=result.returncode == 0,
            stdout=result.stdout,
            stderr=result.stderr,
            chart_paths=charts,
        )
    except subprocess.TimeoutExpired:
        return ExecutionResult(
            success=False,
            stdout="",
            stderr="Execution timed out",
        )
    finally:
        os.unlink(script_path)
