import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from parsers.csv_parser import parse_csv
from models.schemas import ParsedFile

FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def test_parse_csv_returns_parsed_file():
    path = os.path.join(FIXTURE_DIR, "sample.csv")
    result = parse_csv(path, "sample.csv")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "csv"
    assert result.metadata.filename == "sample.csv"


def test_parse_csv_extracts_dataframe_info():
    path = os.path.join(FIXTURE_DIR, "sample.csv")
    result = parse_csv(path, "sample.csv")
    assert "sample" in result.dataframes
    info = result.dataframes["sample"]
    assert info.shape == (4, 4)
    assert "name" in info.columns
    assert "salary" in info.columns
    assert len(info.sample_rows) <= 5
