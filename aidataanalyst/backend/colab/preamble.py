"""Generate Python preamble code to inject data into a Colab kernel."""

import pandas as pd


def build_data_preamble(data_files: dict[str, str]) -> str:
    """Generate Python code that loads data files into a Colab kernel.

    For pickle files (.pkl): reads the DataFrame, converts to CSV, and
    generates inline code that reconstructs the DataFrame from the CSV string
    using pd.read_csv(StringIO(...)).

    For text files (anything not .pkl): reads the text content and embeds it
    as a triple-quoted string inside a DATA_FILES dict.

    Args:
        data_files: Mapping of data name -> file path on disk.

    Returns:
        A string of executable Python code that recreates the data in-memory.
    """
    lines: list[str] = [
        "import pandas as pd",
        "from io import StringIO",
        "",
        "DATA_FILES = {}",
        "",
    ]

    for name, path in data_files.items():
        if path.endswith(".pkl"):
            df = pd.read_pickle(path)
            csv_string = df.to_csv(index=False)
            escaped_csv = csv_string.replace("\\", "\\\\").replace('"""', '""\\"')
            lines.append(f'DATA_FILES["{name}"] = """{escaped_csv}"""')
            lines.append(
                f'{name} = pd.read_csv(StringIO(DATA_FILES["{name}"]))'
            )
            lines.append("")
        else:
            with open(path, "r", encoding="utf-8") as f:
                text_content = f.read()
            escaped_text = text_content.replace("\\", "\\\\").replace('"""', '""\\"')
            lines.append(f'DATA_FILES["{name}"] = """{escaped_text}"""')
            lines.append("")

    return "\n".join(lines)
