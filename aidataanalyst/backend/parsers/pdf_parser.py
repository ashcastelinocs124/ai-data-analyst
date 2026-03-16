import os
import fitz  # PyMuPDF
import pdfplumber
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_pdf(file_path: str, filename: str) -> ParsedFile:
    # Extract text with PyMuPDF
    doc = fitz.open(file_path)
    pages_text = []
    for i, page in enumerate(doc, 1):
        text = page.get_text().strip()
        if text:
            pages_text.append(f"--- Page {i} ---\n{text}")
    doc.close()

    # Extract tables with pdfplumber
    dataframes = {}
    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()
            for j, table in enumerate(tables):
                if len(table) < 2:
                    continue
                headers = [str(h or f"col_{k}") for k, h in enumerate(table[0])]
                rows = []
                for row in table[1:]:
                    rows.append({headers[k]: str(cell or "") for k, cell in enumerate(row)})
                table_name = f"page_{i}_table_{j}"
                dataframes[table_name] = DataFrameInfo(
                    name=table_name,
                    columns=headers,
                    dtypes={h: "object" for h in headers},
                    shape=(len(rows), len(headers)),
                    sample_rows=rows[:5],
                )

    metadata = FileMetadata(
        filename=filename,
        file_type="pdf",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(
        metadata=metadata,
        dataframes=dataframes,
        text_content="\n\n".join(pages_text) if pages_text else None,
    )
