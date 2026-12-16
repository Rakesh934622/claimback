from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import fitz
from extraction.ocr import ocr_page_image

MIN_TEXT_CHARS_PER_PAGE = 20


@dataclass(frozen=True)
class PageText:
    page: int
    text: str
    used_ocr: bool = False


def extract_pdf_pages(
    pdf_path: str | Path,
    ocr_fn: Callable[[bytes], str] | None = None,
) -> list[PageText]:
    """Extract text from each PDF page (1-indexed), falling back to OCR on sparse pages."""
    path = Path(pdf_path)
    if not path.exists() or not path.is_file():
        raise ValueError(f"PDF file not found: {path.name}")
    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    try:
        doc = fitz.open(path)
    except Exception as exc:
        raise ValueError(f"Unreadable or corrupted PDF file: {path.name}") from exc

    pages: list[PageText] = []
    try:
        if doc.page_count == 0:
            raise ValueError("Uploaded PDF has zero pages.")
        for idx in range(doc.page_count):
            page = doc.load_page(idx)
            raw_text = (page.get_text("text") or "").strip()
            if len(raw_text) >= MIN_TEXT_CHARS_PER_PAGE:
                pages.append(PageText(page=idx + 1, text=raw_text, used_ocr=False))
                continue

            pix = page.get_pixmap(dpi=150)
            ocr_text = ocr_page_image(pix.tobytes("png"), ocr_fn=ocr_fn).strip()
            combined = ocr_text or raw_text
            pages.append(PageText(page=idx + 1, text=combined, used_ocr=bool(ocr_text)))
    finally:
        doc.close()

    return pages
