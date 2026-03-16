import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from parsers.router import parse_file
from models.schemas import ParsedFile

FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def test_parse_csv_via_router():
    path = os.path.join(FIXTURE_DIR, "sample.csv")
    result = parse_file(path, "sample.csv")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "csv"


def test_parse_unsupported_format():
    with pytest.raises(ValueError, match="Unsupported file type"):
        parse_file("/tmp/fake.xyz", "fake.xyz")
