import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from models.schemas import (
    FileMetadata,
    DataFrameInfo,
    ParsedFile,
    AnalysisRequest,
    AnalysisStep,
    AnalysisResult,
    ChatMessage,
    SessionState,
)


def test_file_metadata():
    meta = FileMetadata(filename="test.csv", file_type="csv", size_bytes=1024)
    assert meta.filename == "test.csv"
    assert meta.file_type == "csv"


def test_dataframe_info():
    info = DataFrameInfo(
        name="sheet1",
        columns=["a", "b"],
        dtypes={"a": "int64", "b": "object"},
        shape=(100, 2),
        sample_rows=[{"a": 1, "b": "x"}],
    )
    assert info.shape == (100, 2)


def test_parsed_file():
    meta = FileMetadata(filename="test.csv", file_type="csv", size_bytes=100)
    pf = ParsedFile(metadata=meta, dataframes={}, text_content="hello")
    assert pf.text_content == "hello"


def test_analysis_result():
    step = AnalysisStep(description="Check nulls", code="df.isnull().sum()", output="0", success=True)
    result = AnalysisResult(summary="No nulls found", steps=[step], chart_paths=[])
    assert len(result.steps) == 1


def test_chat_message():
    msg = ChatMessage(role="user", content="What is the average?")
    assert msg.role == "user"
