import os
import pandas as pd
from models.schemas import ParsedFile, FileMetadata, DataFrameInfo


def parse_csv(file_path: str, filename: str) -> ParsedFile:
    df = pd.read_csv(file_path)
    name = os.path.splitext(filename)[0]

    info = DataFrameInfo(
        name=name,
        columns=df.columns.tolist(),
        dtypes={col: str(dtype) for col, dtype in df.dtypes.items()},
        shape=(len(df), len(df.columns)),
        sample_rows=df.head(5).to_dict(orient="records"),
    )

    metadata = FileMetadata(
        filename=filename,
        file_type="csv",
        size_bytes=os.path.getsize(file_path),
    )

    return ParsedFile(metadata=metadata, dataframes={name: info})
