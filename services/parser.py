import re

from pypdf import PdfReader


SECTION_MARKERS = [
    "Profile:",
    "Summary",
    "Professional Summary",
    "Objective",
    "Technical Skills",
    "Skills",
    "Experience:",
    "Work Experience",
    "Education:",
    "Projects:",
    "Certification",
    "Certifications",
]

PRIORITY_START_MARKERS = [
    "Profile:",
    "Summary",
    "Professional Summary",
    "Objective",
    "Technical Skills",
    "Experience:",
    "Work Experience",
]


def _clean_text(text: str) -> str:

    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    lines = []

    for line in text.splitlines():
        stripped = line.strip()

        if stripped:
            lines.append(stripped)

    return "\n".join(lines).strip()


def _reorder_sections(text: str) -> str:

    lower_text = text.lower()

    for marker in PRIORITY_START_MARKERS:
        index = lower_text.find(
            marker.lower()
        )

        if index != -1:
            return (
                text[index:]
                + "\n\n"
                + text[:index]
            ).strip()

    return text


def _extract_with_pypdf(pdf_path: str) -> str:

    reader = PdfReader(pdf_path)
    chunks = []

    for page in reader.pages:
        extracted = page.extract_text()

        if extracted:
            chunks.append(extracted)

    return "\n".join(chunks)


def _extract_with_pymupdf(pdf_path: str) -> str:

    import fitz

    document = fitz.open(pdf_path)
    chunks = []

    for page in document:
        chunks.append(
            page.get_text("text")
        )

    document.close()

    return "\n".join(chunks)


def extract_text_from_pdf(
    pdf_path: str
) -> str | None:

    try:
        text = _extract_with_pymupdf(pdf_path)
    except Exception:
        text = _extract_with_pypdf(pdf_path)

    if not text or not text.strip():
        return None

    text = _clean_text(text)
    text = _reorder_sections(text)

    return text


def get_resume_preview(
    text: str,
    max_length: int = 2500
) -> str:

    if len(text) <= max_length:
        return text

    return text[:max_length] + "..."
