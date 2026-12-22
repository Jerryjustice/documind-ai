from pathlib import Path

from docx import Document
from openpyxl import Workbook

from app.services.document_processor import extract_text


def test_txt_extraction():
    file_path = Path("uploads/test.txt")
    file_path.write_text(
        "DocuMind AI reads text files.",
        encoding="utf-8"
    )

    result = extract_text(str(file_path))

    assert "DocuMind AI reads text files." in result


def test_docx_extraction():
    file_path = Path("uploads/test.docx")

    document = Document()
    document.add_paragraph("DocuMind AI reads Word documents.")
    document.save(file_path)

    result = extract_text(str(file_path))

    assert "DocuMind AI reads Word documents." in result


def test_xlsx_extraction():
    file_path = Path("uploads/test.xlsx")

    workbook = Workbook()
    sheet = workbook.active
    sheet["A1"] = "DocuMind AI reads Excel files."
    workbook.save(file_path)

    result = extract_text(str(file_path))

    assert "DocuMind AI reads Excel files." in result