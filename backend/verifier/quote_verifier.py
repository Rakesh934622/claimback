import re
from rapidfuzz import fuzz
from api.schemas import Quote
from extraction.pdf_text import PageText

LIGATURE_MAP = str.maketrans(
    {
        "\ufb00": "ff",
        "\ufb01": "fi",
        "\ufb02": "fl",
        "\ufb03": "ffi",
        "\ufb04": "ffl",
        "\u00a0": " ",
    }
)

CANDIDATE_THRESHOLD = 60.0


def normalize_text(text: str) -> str:
    """Normalize PDF ligatures and collapse whitespace for exact quote verification."""
    replaced = text.translate(LIGATURE_MAP)
    return re.sub(r"\s+", " ", replaced).strip()


def verify_quote(quote_text: str, pages: list[PageText]) -> Quote | None:
    """Find candidate page via rapidfuzz, then require exact normalized substring match."""
    norm_quote = normalize_text(quote_text)
    if not norm_quote or not pages:
        return None

    scored_pages: list[tuple[float, PageText, str]] = []
    for page in pages:
        norm_page = normalize_text(page.text)
        if not norm_page:
            continue
        score = fuzz.partial_ratio(norm_quote.lower(), norm_page.lower())
        if score >= CANDIDATE_THRESHOLD:
            scored_pages.append((score, page, norm_page))

    scored_pages.sort(key=lambda item: item[0], reverse=True)
    for _, page, norm_page in scored_pages:
        if norm_quote in norm_page:
            return Quote(text=norm_quote, page=page.page, verified=True)

    return None


def verify_quotes(candidates: list[str], pages: list[PageText]) -> list[Quote]:
    """Verify candidate quotes and block any quote that fails exact normalized matching."""
    verified: list[Quote] = []
    for candidate in candidates:
        match = verify_quote(candidate, pages)
        if match is not None:
            verified.append(match)
    return verified
