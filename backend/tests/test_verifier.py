from extraction.pdf_text import PageText
from verifier.quote_verifier import normalize_text, verify_quote, verify_quotes


def test_ligature_and_whitespace_normalization():
    raw = "Bene\ufb01t   after\n\t60\u00a0months  of  \ufb02ow"
    assert normalize_text(raw) == "Benefit after 60 months of flow"


def test_verify_quote_exact_match_after_normalization():
    pages = [
        PageText(page=1, text="General definitions."),
        PageText(
            page=12,
            text="Moratorium Clause: After 60   continuous months, bene\ufb01ts cannot be contested.",
        ),
    ]
    quote = verify_quote("After 60 continuous months, benefits cannot be contested.", pages)
    assert quote is not None
    assert quote.verified is True
    assert quote.page == 12


def test_deliberate_misquote_altered_number_is_blocked():
    pages = [PageText(page=5, text="Waiting period is 30 days from policy inception.")]
    assert verify_quote("Waiting period is 45 days from policy inception.", pages) is None


def test_deliberate_misquote_fabricated_clause_is_blocked():
    pages = [PageText(page=3, text="Pre-existing diseases are covered after 36 months.")]
    verified = verify_quotes(
        [
            "Pre-existing diseases are covered after 36 months.",
            "All pre-existing diseases are excluded permanently.",
        ],
        pages,
    )
    assert len(verified) == 1
    assert verified[0].page == 3
