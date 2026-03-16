import os
from pptx import Presentation
from pptx.table import Table
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_pptx(file_path: str, filename: str) -> ParsedFile:
    prs = Presentation(file_path)
    slides_text = []
    dataframes = {}

    for i, slide in enumerate(prs.slides, 1):
        slide_lines = [f"--- Slide {i} ---"]
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    text = paragraph.text.strip()
                    if text:
                        slide_lines.append(text)
            if shape.has_table:
                table: Table = shape.table
                headers = [cell.text for cell in table.rows[0].cells]
                rows = []
                for row in table.rows[1:]:
                    rows.append({headers[j]: cell.text for j, cell in enumerate(row.cells)})
                table_name = f"slide_{i}_table"
                dataframes[table_name] = DataFrameInfo(
                    name=table_name,
                    columns=headers,
                    dtypes={h: "object" for h in headers},
                    shape=(len(rows), len(headers)),
                    sample_rows=rows[:5],
                )
        slides_text.append("\n".join(slide_lines))

    metadata = FileMetadata(
        filename=filename,
        file_type="pptx",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(
        metadata=metadata,
        dataframes=dataframes,
        text_content="\n\n".join(slides_text),
    )
