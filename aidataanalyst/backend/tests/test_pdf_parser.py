import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from parsers.pdf_parser import parse_pdf
from models.schemas import ParsedFile


@pytest.fixture
def sample_pdf(tmp_path):
    import fitz
    path = tmp_path / "sample.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Quarterly Report\n\nRevenue: $1.2M\nExpenses: $800K\nProfit: $400K")
    doc.save(str(path))
    doc.close()
    return str(path)


def test_parse_pdf_returns_parsed_file(sample_pdf):
    result = parse_pdf(sample_pdf, "sample.pdf")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "pdf"


def test_parse_pdf_extracts_text(sample_pdf):
    result = parse_pdf(sample_pdf, "sample.pdf")
    assert result.text_content is not None
    assert "Quarterly Report" in result.text_content
    assert "Revenue" in result.text_content
