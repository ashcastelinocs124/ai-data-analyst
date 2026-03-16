import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import pytest
from parsers.excel_parser import parse_excel
from models.schemas import ParsedFile


@pytest.fixture
def sample_excel(tmp_path):
    path = tmp_path / "sample.xlsx"
    df1 = pd.DataFrame({"product": ["A", "B"], "revenue": [100, 200]})
    df2 = pd.DataFrame({"region": ["North", "South"], "count": [10, 20]})
    with pd.ExcelWriter(path) as writer:
        df1.to_excel(writer, sheet_name="Sales", index=False)
        df2.to_excel(writer, sheet_name="Regions", index=False)
    return str(path)


def test_parse_excel_returns_parsed_file(sample_excel):
    result = parse_excel(sample_excel, "sample.xlsx")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "excel"


def test_parse_excel_extracts_all_sheets(sample_excel):
    result = parse_excel(sample_excel, "sample.xlsx")
    assert "Sales" in result.dataframes
    assert "Regions" in result.dataframes


def test_parse_excel_sheet_shapes(sample_excel):
    result = parse_excel(sample_excel, "sample.xlsx")
    assert result.dataframes["Sales"].shape == (2, 2)
    assert result.dataframes["Regions"].shape == (2, 2)
    assert "product" in result.dataframes["Sales"].columns
