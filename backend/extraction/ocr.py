from collections.abc import Callable


def ocr_page_image(
    image_bytes: bytes,
    ocr_fn: Callable[[bytes], str] | None = None,
) -> str:
    """Run vision OCR fallback on rendered page PNG bytes; returns empty string if unconfigured."""
    if ocr_fn is None or not image_bytes:
        return ""
    try:
        return (ocr_fn(image_bytes) or "").strip()
    except Exception:
        return ""
