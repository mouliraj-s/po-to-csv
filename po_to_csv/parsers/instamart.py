"""Instamart (Swiggy) purchase orders.

These arrive from Scootsy Logistics with a single ruled table per page. The PO
details sit in one cell as "Key : value" lines, the line items sit in the same
table under an "S. No / Item Code / Item Desc / HSN Code / Qty / MRP ..." header.
"""

import re

from ..common import (cell, cell_lines, city_from_address, column_index,
                      iso_date, money, number)
from ..model import Line, PurchaseOrder

NAME = "Instamart"


def matches(doc):
    for table in doc["tables"]:
        for row in table:
            cells = [cell(c) for c in row]
            if "Item Desc" in cells and any(c.startswith("Qty") for c in cells):
                return True
    return False


def _header(table):
    for index, row in enumerate(table):
        cells = [cell(c) for c in row]
        if "Item Desc" in cells and any(c.startswith("Qty") for c in cells):
            return index
    return None


def _po_cell(table):
    for row in table:
        for value in row:
            if cell(value).startswith("PO No"):
                return value
    return ""


def _shipping_address(table):
    for r, row in enumerate(table):
        for c, value in enumerate(row):
            if cell(value).lower() == "shipping address":
                for below in table[r + 1:]:
                    if c < len(below) and cell(below[c]):
                        return below[c]
    return ""


def parse(doc, source_file=""):
    warnings = []
    table = None
    header_index = None
    table_index = 0
    for position, candidate in enumerate(doc["tables"]):
        header_index = _header(candidate)
        if header_index is not None:
            table = candidate
            table_index = position
            break
    if table is None:
        raise ValueError("no Instamart line-item table found")

    header = table[header_index]
    c_code = column_index(header, "Item Code")
    c_desc = column_index(header, "Item Desc")
    c_hsn = column_index(header, "HSN")
    c_qty = column_index(header, "Qty")
    c_mrp = column_index(header, "MRP")
    c_unit = column_index(header, "Unit")
    c_total = column_index(header, "Total")

    # The detail cell is a block of "Key : value" lines. Read it as one string
    # so a line that wraps in a narrow column still parses.
    po_text = cell(_po_cell(table))
    date_pattern = r"([A-Za-z]{3}[a-z]*\s+\d{1,2},?\s+\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}-[A-Za-z]{3}-\d{4})"
    po_number = ""
    po_date = ""
    po_expiry = ""
    match = re.search(r"PO No\s*:\s*([A-Za-z0-9\-]+)", po_text)
    if match:
        po_number = match.group(1)
    match = re.search(rf"PO Expiry Date\s*:\s*{date_pattern}", po_text)
    if match:
        po_expiry = iso_date(match.group(1))
    match = re.search(rf"PO Date\s*:\s*{date_pattern}", po_text)
    if match:
        po_date = iso_date(match.group(1))

    po_value = ""
    for candidate in doc["tables"]:
        for row in candidate:
            for value in row:
                match = re.search(r"Grand Total \(INR\)\s*([\d.,]+)", cell(value))
                if match:
                    po_value = money(match.group(1))

    # Items can run past the first page, so keep reading the tables that follow.
    stream = list(table[header_index + 1:])
    for later in doc["tables"][table_index + 1:]:
        stream.extend(later)

    lines = []
    for row in stream:
        cells = [cell(c) for c in row]
        if c_unit is not None and c_unit < len(cells) and cells[c_unit] == "Total":
            break
        if not cells or not cells[0].isdigit():
            continue
        description = cell(row[c_desc]) if c_desc is not None else ""
        lines.append(
            Line(
                sku_code=cell(row[c_code]) if c_code is not None else "",
                description=description,
                quantity=number(row[c_qty]) if c_qty is not None else "",
                mrp=money(row[c_mrp]) if c_mrp is not None else "",
                unit_cost=money(row[c_unit]) if c_unit is not None else "",
                line_total=money(row[c_total]) if c_total is not None else "",
            )
        )

    address_lines = cell_lines(_shipping_address(table))
    facility = ""
    for line in address_lines:
        if re.match(r"^[A-Z]{3}\s+\S", line) and "GSTIN" not in line.upper():
            facility = line.split(",")[0].strip()
            break
    city = city_from_address(address_lines, facility)

    if not po_number:
        warnings.append("PO number not found")
    if not po_value:
        warnings.append("grand total not found")
    if not lines:
        warnings.append("no line items found")

    return PurchaseOrder(
        po_number=po_number,
        platform=NAME,
        po_date=po_date,
        po_expiry=po_expiry,
        po_value=po_value,
        facility=facility,
        city=city,
        lines=lines,
        source_file=source_file,
        warnings=warnings,
    )
