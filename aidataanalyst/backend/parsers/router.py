import os
from models.schemas import ParsedFile
from parsers.csv_parser import parse_csv
from parsers.excel_parser import parse_excel
from parsers.pptx_parser import parse_pptx
from parsers.pdf_parser import parse_pdf

EXTENSION_MAP = {
    ".csv": parse_csv,
    ".xlsx": parse_excel,
    ".xls": parse_excel,
    ".pptx": parse_pptx,
    ".pdf": parse_pdf,
}


def parse_file(file_path: str, filename: str) -> ParsedFile:
    ext = os.path.splitext(filename)[1].lower()
    parser = EXTENSION_MAP.get(ext)
    if parser is None:
        raise ValueError(f"Unsupported file type: {ext}")
    return parser(file_path, filename)
