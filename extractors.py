import csv
import io
import json
from pathlib import Path

import pymupdf
from bs4 import BeautifulSoup
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from striprtf.striprtf import rtf_to_text


def extract_document(filename: str, file_bytes: bytes) -> dict:
    extension = Path(filename).suffix.lower()
    pages = []

    if extension == ".pdf":
        with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
            pages = [
                {"page_number": number, "text": page.get_text()}
                for number, page in enumerate(document, start=1)
            ]
        text = "\n\n".join(page["text"] for page in pages)
        file_type = "PDF"
    elif extension in {".txt", ".md"}:
        text = file_bytes.decode("utf-8-sig", errors="replace")
        file_type = "TXT" if extension == ".txt" else "MD"
    elif extension == ".json":
        value = json.loads(file_bytes.decode("utf-8-sig"))
        text = json.dumps(value, ensure_ascii=False, indent=2)
        file_type = "JSON"
    elif extension == ".docx":
        document = Document(io.BytesIO(file_bytes))
        content = [paragraph.text for paragraph in document.paragraphs]
        content.extend(
            " | ".join(cell.text for cell in row.cells)
            for table in document.tables
            for row in table.rows
        )
        text = "\n".join(line for line in content if line)
        file_type = "DOCX"
    elif extension == ".pptx":
        presentation = Presentation(io.BytesIO(file_bytes))
        pages = [
            {
                "page_number": number,
                "text": "\n".join(
                    shape.text
                    for shape in slide.shapes
                    if shape.has_text_frame and shape.text.strip()
                ),
            }
            for number, slide in enumerate(presentation.slides, start=1)
        ]
        text = "\n\n".join(page["text"] for page in pages)
        file_type = "PPTX"
    elif extension == ".rtf":
        text = rtf_to_text(file_bytes.decode("utf-8", errors="replace"))
        file_type = "RTF"
    elif extension == ".csv":
        rows = csv.reader(io.StringIO(file_bytes.decode("utf-8-sig", errors="replace")))
        text = "\n".join("\t".join(row) for row in rows)
        file_type = "CSV"
    elif extension in {".html", ".htm"}:
        soup = BeautifulSoup(file_bytes, "html.parser")
        for element in soup(["script", "style"]):
            element.decompose()
        text = soup.get_text(separator="\n", strip=True)
        file_type = "HTML"
    elif extension == ".xlsx":
        workbook = load_workbook(
            io.BytesIO(file_bytes),
            read_only=True,
            data_only=True,
        )
        sheets = []
        try:
            for worksheet in workbook.worksheets:
                sheet_text = "\n".join(
                    "\t".join("" if value is None else str(value) for value in row)
                    for row in worksheet.iter_rows(values_only=True)
                ).strip()
                if sheet_text:
                    sheets.append(sheet_text)
        finally:
            workbook.close()
        text = "\n\n".join(sheets)
        file_type = "XLSX"
    else:
        raise ValueError(f"Unsupported file type: {extension or '(no extension)'}")

    return {
        "text": text,
        "file_type": file_type,
        "total_words": len(text.split()),
        "total_characters": len(text),
        "pages": pages,
    }
