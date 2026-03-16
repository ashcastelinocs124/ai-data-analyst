import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from pptx import Presentation
from parsers.pptx_parser import parse_pptx
from models.schemas import ParsedFile


@pytest.fixture
def sample_pptx(tmp_path):
    path = tmp_path / "sample.pptx"
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Q4 Revenue Report"
    slide.placeholders[1].text = "Company Overview"
    slide2 = prs.slides.add_slide(prs.slide_layouts[1])
    slide2.shapes.title.text = "Key Findings"
    tf = slide2.placeholders[1].text_frame
    tf.text = "Revenue grew 12%"
    tf.add_paragraph().text = "Costs decreased 5%"
    prs.save(str(path))
    return str(path)


def test_parse_pptx_returns_parsed_file(sample_pptx):
    result = parse_pptx(sample_pptx, "sample.pptx")
    assert isinstance(result, ParsedFile)
    assert result.metadata.file_type == "pptx"


def test_parse_pptx_extracts_text(sample_pptx):
    result = parse_pptx(sample_pptx, "sample.pptx")
    assert result.text_content is not None
    assert "Q4 Revenue Report" in result.text_content
    assert "Revenue grew 12%" in result.text_content
