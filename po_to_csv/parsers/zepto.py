"""Zepto purchase orders.

The PO details sit in a "Label: value" grid, the line items under a header with
"Material Code", "Item Description", "SKU Code", "HSN Code", "EAN No",
"Quantity", "MRP/RSP", "Unit Base Cost", "Taxable Value INR" and "Total(INR)".
"""

import re

from ..common import (cell, cell_lines, city_from_address, column_index,
                      iso_date, label_value, money, number)
from ..model import Line, PurchaseOrder

NAME = "Zepto"

FACILITY = re.compile(r"([A-Z]{3}-[A-Z0-9]+(?:-[A-Z0-9]+)*)\s*\(([A-Z]{3}\d{3}[A-Z])\)")


def matches(doc):
    for table in doc["tables"]:
        for row in table:
            cells = [cell(c) for c in row]
            if "Material Code" in cells and any("EAN" in c for c in cells):
                return True
    return False


def _table_and_header(tables):
    for position, table in enumerate(tables):
        for index, row in enumerate(table):
            cells = [cell(c) for c in row]
            if "Material Code" in cells and any("EAN" in c for c in cells):
                return table, index, position
    return None, None, None


def parse(doc, source_file=""):
    warnings = []
    table, header_index, table_index = _table_and_header(doc["tables"])
    if table is None:
        raise ValueError("no Zepto line-item table found")

    header = table[header_index]
    c_code = column_index(header, "Material Code")
    c_desc = column_index(header, "Item Description")
    c_sku = column_index(header, "SKU Code")
    c_qty = column_index(header, "Quantity")
    c_mrp = column_index(header, "MRP")
    c_unit = column_index(header, "Unit")
    c_total = len(header) - 1
    for index in range(len(header) - 1, -1, -1):
        if "total" in cell(header[index]).lower():
            c_total = index
            break

    po_number = label_value(table, "PO No:")
    po_date = iso_date(label_value(table, "PO Date:"))
    po_expiry = iso_date(label_value(table, "PO Expiry Date:"))

    # Items can run past the first page, so keep reading the tables that follow.
    stream = list(table[header_index + 1:])
    for later in doc["tables"][table_index + 1:]:
        stream.extend(later)

    lines = []
    totals_from = 0
    for r, row in enumerate(stream):
        cells = [cell(c) for c in row]
        if not cells or not cells[0].isdigit():
            continue
        quantity = number(row[c_qty]) if c_qty is not None else ""
        if not quantity:
            continue
        totals_from = r
        sku = cell(row[c_sku]) if c_sku is not None else ""
        sku = re.sub(r"\s+", "", sku)
        lines.append(
            Line(
                sku_code=cell(row[c_code]) if c_code is not None else "",
                description=cell(row[c_desc]) if c_desc is not None else "",
                quantity=quantity,
                mrp=money(row[c_mrp]) if c_mrp is not None else "",
                unit_cost=money(row[c_unit]) if c_unit is not None else "",
                line_total=money(row[c_total]) if c_total is not None else "",
            )
        )

    # The totals block prints taxable, tax and grand total one under the other,
    # in a cell that does not line up with the item columns.
    po_value = ""
    for row in stream[totals_from + 1:]:
        if "amount in words" in " ".join(cell(c) for c in row).lower():
            continue
        for value in reversed(row):
            text = cell(value)
            if re.fullmatch(r"[\d,]+(?:\.\d+)?", text):
                po_value = text.replace(",", "")
                break

    summed = 0.0
    for line in lines:
        try:
            summed += float(line.line_total)
        except ValueError:
            pass
    if po_value and lines:
        try:
            if abs(float(po_value) - summed) > 0.05:
                warnings.append(
                    f"printed total {po_value} does not match the sum of line totals {summed:.2f}"
                )
        except ValueError:
            pass
    if not po_value and lines:
        po_value = f"{summed:.2f}"
        warnings.append("grand total not printed, used the sum of line totals")

    facility = ""
    address_lines = []
    for line in cell_lines(doc["text"]):
        match = FACILITY.search(line)
        if match and not facility:
            facility = match.group(1)
        address_lines.append(line)
    city = city_from_address(address_lines, facility)

    if not po_number:
        warnings.append("PO number not found")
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
