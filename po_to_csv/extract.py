"""Turn a PDF into the two things the parsers need: text and tables."""

import pdfplumber


def read_pdf(path):
    """Return {"text": <all page text>, "tables": [<table>, ...]}.

    A table is a list of rows; each row is a list of cell strings (or None).
    pdfplumber finds the ruled tables these buyers use, which is far steadier
    than guessing column positions from raw text.
    """
    text_parts = []
    tables = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")
            tables.extend(page.extract_tables())
    return {"text": "\n".join(text_parts), "tables": tables}
