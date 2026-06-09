from pathlib import Path

import pdfplumber
import PyPDF2


ALLOWED_EXTENSIONS = {"pdf"}


class PDFParseError(ValueError):
    """Raised when a resume PDF cannot be validated or parsed."""


def validate_pdf_upload(file_storage, max_size_mb=8):
    errors = []

    if file_storage is None or not file_storage.filename:
        return ["Upload a resume PDF before running the analysis."]

    filename = file_storage.filename.strip()
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in ALLOWED_EXTENSIONS:
        errors.append("Only PDF resumes are supported.")

    stream = file_storage.stream
    current_position = stream.tell()
    stream.seek(0, 2)
    size_bytes = stream.tell()
    stream.seek(0)
    header = stream.read(4)
    stream.seek(current_position)

    max_size_bytes = max_size_mb * 1024 * 1024
    if size_bytes == 0:
        errors.append("The uploaded PDF appears to be empty.")
    elif size_bytes > max_size_bytes:
        errors.append(f"Resume PDF must be {max_size_mb} MB or smaller.")

    if header != b"%PDF":
        errors.append("The uploaded file does not appear to be a valid PDF.")

    return errors


def extract_text_from_pdf(file_path):
    path = Path(file_path)
    if path.suffix.lower() != ".pdf":
        raise PDFParseError("Only PDF files can be analyzed.")

    text = _extract_with_pdfplumber(path)
    if not text.strip():
        text = _extract_with_pypdf2(path)

    normalized_text = _normalize_extracted_text(text)
    if not normalized_text:
        raise PDFParseError(
            "Unable to extract readable text from this PDF. "
            "Scanned image resumes need OCR before ATS analysis."
        )
    return normalized_text


def _extract_with_pdfplumber(path):
    try:
        chunks = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text(x_tolerance=1, y_tolerance=3) or ""
                chunks.append(page_text)
        return "\n".join(chunks)
    except Exception:
        return ""


def _extract_with_pypdf2(path):
    try:
        chunks = []
        with path.open("rb") as pdf_file:
            reader = PyPDF2.PdfReader(pdf_file)
            if reader.is_encrypted:
                raise PDFParseError("Encrypted resume PDFs cannot be analyzed.")
            for page in reader.pages:
                chunks.append(page.extract_text() or "")
        return "\n".join(chunks)
    except PDFParseError:
        raise
    except Exception as exc:
        raise PDFParseError("Unable to parse the uploaded PDF.") from exc


def _normalize_extracted_text(text):
    lines = []
    for raw_line in text.replace("\r", "\n").split("\n"):
        line = " ".join(raw_line.split())
        if line:
            lines.append(line)
    return "\n".join(lines)
