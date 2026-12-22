from pathlib import Path

from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook


def extract_text(file_path: str) -> str:
    """
    Extract text from supported document formats.
    """

    file = Path(file_path)
    extension = file.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(file_path)

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    elif extension == ".docx":
        document = Document(file_path)

        text = []

        for paragraph in document.paragraphs:
            text.append(paragraph.text)

        return "\n".join(text)

    elif extension == ".xlsx":
        workbook = load_workbook(file_path, data_only=True)

        text = []

        for sheet in workbook.worksheets:
            text.append(f"Sheet: {sheet.title}")

            for row in sheet.iter_rows(values_only=True):
                row_text = " ".join(
                    str(cell) for cell in row if cell is not None
                )

                if row_text:
                    text.append(row_text)

        return "\n".join(text)

    elif extension in [".txt", ".md"]:
        return file.read_text(encoding="utf-8")

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )