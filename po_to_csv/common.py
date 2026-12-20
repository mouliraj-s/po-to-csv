"""Small helpers shared by the platform parsers."""

import re
from datetime import datetime

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

# Facility prefixes these buyers put on their warehouses. Used only when the
# address text does not name a city.
CITY_BY_PREFIX = {
    "CHN": "Chennai", "MUM": "Mumbai", "BLR": "Bengaluru", "GUR": "Gurugram",
    "DEL": "Delhi", "HYD": "Hyderabad", "KOL": "Kolkata", "PUN": "Pune",
    "AMD": "Ahmedabad", "JAI": "Jaipur", "LKO": "Lucknow", "KOC": "Kochi",
    "COI": "Coimbatore", "NAG": "Nagpur", "IND": "Indore", "LUD": "Ludhiana",
}

CITY_NAMES = [
    "Bengaluru", "Bangalore", "Mumbai", "Chennai", "Gurugram", "Gurgaon",
    "Delhi", "Noida", "Hyderabad", "Pune", "Kolkata", "Ahmedabad", "Jaipur",
    "Lucknow", "Kochi", "Coimbatore", "Chandigarh", "Indore", "Nagpur",
]


def cell(value):
    """Collapse a table cell to a single line of text."""
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def cell_lines(value):
    """Split a table cell into its original lines, trimmed."""
    if value is None:
        return []
    return [ln.strip() for ln in str(value).splitlines() if ln.strip()]


def number(value):
    """Keep a numeric cell as a clean string, dropping currency noise."""
    text = cell(value).replace(",", "").replace("\u20b9", "")
    text = text.replace("INR", "").strip()
    match = re.search(r"-?\d+(?:\.\d+)?", text)
    return match.group(0) if match else ""


def money(value):
    """Same as number() but keeps two decimals when the source has them."""
    return number(value)


def iso_date(value):
    """Normalise 'Dec 15, 2026', '15-Dec-2026' and '2026-12-15' to 2026-12-15."""
    text = cell(value)
    if not text:
        return ""
    match = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
    if match:
        return match.group(0)
    match = re.search(r"([A-Za-z]{3})[a-z]*\s+(\d{1,2}),?\s+(\d{4})", text)
    if match:
        month = MONTHS.get(match.group(1).lower())
        if month:
            return f"{match.group(3)}-{month:02d}-{int(match.group(2)):02d}"
    match = re.search(r"(\d{1,2})[- ]([A-Za-z]{3})[a-z]*[- ](\d{4})", text)
    if match:
        month = MONTHS.get(match.group(2).lower())
        if month:
            return f"{match.group(3)}-{month:02d}-{int(match.group(1)):02d}"
    for fmt in ("%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return ""


def find_table(tables, *keywords):
    """Return (table, header_row_index) for the first table holding all keywords."""
    for table in tables:
        for index, row in enumerate(table):
            cells = [cell(c) for c in row]
            joined = " | ".join(cells).lower()
            if all(k.lower() in joined for k in keywords):
                return table, index
    return None, None


def column_index(header, *keywords):
    """Index of the first header cell containing any of the keywords."""
    for index, value in enumerate(header):
        text = cell(value).lower()
        for keyword in keywords:
            if keyword.lower() in text:
                return index
    return None


def label_value(rows, label):
    """Value of a 'Label: value' pair sitting in the same row of any table."""
    wanted = label.rstrip(":").strip().lower()
    for row in rows:
        cells = [cell(c) for c in row]
        for index, value in enumerate(cells):
            if value.rstrip(":").strip().lower() == wanted:
                for following in cells[index + 1:]:
                    if following:
                        return following
    return ""


def city_from_address(address_lines, facility_line=""):
    """Best-effort city: the facility prefix (BLR, CHN, GUR ...) when it is a
    known one, then a clean 'City, State, PIN' address line, then any city name
    in the address."""
    prefix = re.match(r"^([A-Z]{3})[\s\-]", cell(facility_line))
    if prefix:
        city = CITY_BY_PREFIX.get(prefix.group(1))
        if city:
            return city
    for line in address_lines:
        match = re.match(r"^([A-Za-z ]+?),\s*[A-Za-z .]+?,?\s*\d{6}$", line.strip())
        if match:
            candidate = match.group(1).strip()
            if len(candidate) > 2:
                return candidate
    joined = " ".join(address_lines)
    for name in CITY_NAMES:
        if re.search(rf"\b{name}\b", joined, re.IGNORECASE):
            return name
    return ""
