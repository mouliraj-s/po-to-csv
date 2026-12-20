"""Platform parsers and the order they are tried in."""

from . import firstclub, instamart, zepto

PARSERS = [instamart, zepto, firstclub]


def detect(doc):
    """Return the first parser whose structural signature matches the document."""
    for parser in PARSERS:
        if parser.matches(doc):
            return parser
    return None
