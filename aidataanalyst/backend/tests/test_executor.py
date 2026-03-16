import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
import pandas as pd
from sandbox.executor import execute_code, ExecutionResult


def test_execute_simple_code():
    result = execute_code("print(1 + 1)", data_dir=None)
    assert isinstance(result, ExecutionResult)
    assert result.success is True
    assert "2" in result.stdout


def test_execute_with_dataframe(tmp_path):
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    df.to_pickle(tmp_path / "test_data.pkl")
    code = 'import pandas as pd\ndf = pd.read_pickle(DATA_FILES["test_data"])\nprint(df["a"].sum())'
    result = execute_code(code, data_dir=str(tmp_path), data_files={"test_data": str(tmp_path / "test_data.pkl")})
    assert result.success is True
    assert "6" in result.stdout


def test_execute_timeout():
    code = "import time\ntime.sleep(60)"
    result = execute_code(code, data_dir=None, timeout=2)
    assert result.success is False
    assert "timeout" in result.stderr.lower() or "timed out" in result.stderr.lower()


def test_blocked_imports():
    code = "import subprocess\nsubprocess.run(['ls'])"
    result = execute_code(code, data_dir=None)
    assert result.success is False


def test_execute_captures_chart(tmp_path):
    code = """
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.figure()
plt.plot([1, 2, 3], [1, 4, 9])
plt.savefig(CHART_DIR + '/test_chart.png')
print('chart saved')
"""
    chart_dir = str(tmp_path / "charts")
    os.makedirs(chart_dir)
    result = execute_code(code, data_dir=None, chart_dir=chart_dir)
    assert result.success is True
    assert len(result.chart_paths) == 1
