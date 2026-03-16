import os
import pandas as pd
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_excel(file_path: str, filename: str) -> ParsedFile:
    sheets = pd.read_excel(file_path, sheet_name=None)
    dataframes = {}

    for sheet_name, df in sheets.items():
        dataframes[sheet_name] = DataFrameInfo(
            name=sheet_name,
            columns=df.columns.tolist(),
            dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
            shape=(len(df), len(df.columns)),
            sample_rows=df.head(5).to_dict(orient="records"),
        )

    metadata = FileMetadata(
        filename=filename,
        file_type="excel",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(metadata=metadata, dataframes=dataframes)
