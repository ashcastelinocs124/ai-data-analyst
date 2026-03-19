import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import pytest
from colab.preamble import build_data_preamble


def test_pickle_file_generates_read_csv(tmp_path):
    """Pickle file produces code with pd.read_csv, StringIO, and the data name."""
    df = pd.DataFrame({"x": [10, 20, 30], "y": [1.1, 2.2, 3.3]})
    pkl_path = str(tmp_path / "sales.pkl")
    df.to_pickle(pkl_path)

    code = build_data_preamble({"sales": pkl_path})

    assert "pd.read_csv" in code
    assert "StringIO" in code
    assert "sales" in code
    assert "DATA_FILES" in code


def test_text_file_embedded_in_data_files(tmp_path):
    """Text file content is embedded inside DATA_FILES dict."""
    text_content = "This is a summary of Q3 earnings.\nRevenue grew 15%."
    txt_path = str(tmp_path / "report.txt")
    with open(txt_path, "w") as f:
        f.write(text_content)

    code = build_data_preamble({"report": txt_path})

    assert "DATA_FILES" in code
    assert "report" in code
    assert "This is a summary of Q3 earnings." in code
    assert "Revenue grew 15%." in code
    # Text files should NOT produce pd.read_csv calls for that entry
    assert 'pd.read_csv(StringIO(DATA_FILES["report"]))' not in code


def test_generated_code_is_executable_pickle(tmp_path):
    """Generated code for a pickle file can be exec'd and DATA_FILES has the key."""
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    pkl_path = str(tmp_path / "mydata.pkl")
    df.to_pickle(pkl_path)

    code = build_data_preamble({"mydata": pkl_path})

    namespace: dict = {}
    exec(code, namespace)

    assert "mydata" in namespace["DATA_FILES"]
    # The variable should also be a DataFrame
    result_df = namespace["mydata"]
    assert isinstance(result_df, pd.DataFrame)
    assert list(result_df.columns) == ["a", "b"]
    assert result_df["a"].tolist() == [1, 2]
    assert result_df["b"].tolist() == [3, 4]


def test_generated_code_is_executable_text(tmp_path):
    """Generated code for a text file can be exec'd and DATA_FILES has the key."""
    txt_path = str(tmp_path / "notes.txt")
    with open(txt_path, "w") as f:
        f.write("Hello world")

    code = build_data_preamble({"notes": txt_path})

    namespace: dict = {}
    exec(code, namespace)

    assert "notes" in namespace["DATA_FILES"]
    assert namespace["DATA_FILES"]["notes"] == "Hello world"


def test_mixed_files(tmp_path):
    """Both pickle and text files work together in a single preamble."""
    df = pd.DataFrame({"col": [100]})
    pkl_path = str(tmp_path / "data.pkl")
    df.to_pickle(pkl_path)

    txt_path = str(tmp_path / "info.txt")
    with open(txt_path, "w") as f:
        f.write("Some contextual info")

    code = build_data_preamble({"data": pkl_path, "info": txt_path})

    namespace: dict = {}
    exec(code, namespace)

    assert "data" in namespace["DATA_FILES"]
    assert "info" in namespace["DATA_FILES"]
    assert isinstance(namespace["data"], pd.DataFrame)
    assert namespace["DATA_FILES"]["info"] == "Some contextual info"


def test_triple_quote_escaping(tmp_path):
    """Triple quotes in content are escaped so the generated code is valid."""
    txt_path = str(tmp_path / "tricky.txt")
    with open(txt_path, "w") as f:
        f.write('He said """hello"""')

    code = build_data_preamble({"tricky": txt_path})

    # The generated code must be executable despite triple quotes in content
    namespace: dict = {}
    exec(code, namespace)

    assert "tricky" in namespace["DATA_FILES"]
    assert "hello" in namespace["DATA_FILES"]["tricky"]
