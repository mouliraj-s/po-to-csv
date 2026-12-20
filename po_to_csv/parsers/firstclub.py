"""FirstClub purchase orders.

Same "Label: value" detail grid as Zepto but a different item header:
"Sr. / Item Description / SKU Code / HSN / COO / Qty / MRP / Unit Cost ...".
"""

import re

from ..common import (cell, cell_lines, city_from_address, column_index,
                      iso_date, label_value, money, number)
from ..model import Line, PurchaseOrder

NAME = "FirstClub"


def matches(doc):
    for table in doc["tables"]:
        for row in table:
            cells = [cell(c) for c in row]
            if "COO" in cells and any("SKU Code" in c for c in cells):
                return True
    return False


def _table_and_header(tables):
    for table in tables:
        for index, row in enumerate(table):
            cells = [cell(c) for c in row]
            if "COO" in cells and any("SKU Code" in c for c in cells):
                return table, index
    return None, None


def parse(doc, source_file=""):
    warnings = []
    table, header_index = _table_and_header(doc["tables"])
    if table is None:
        raise ValueError("no FirstClub line-item table found")

    header = table[header_index]
    c_desc = column_index(header, "Item Description")
    c_sku = column_index(header, "SKU Code")
    c_qty = column_index(header, "Qty")
    c_mrp = column_index(header, "MRP")
    c_unit = column_index(header, "Unit")
    c_total = len(header) - 1
    for index in range(len(header) - 1, -1, -1):
        if "total" in cell(header[index]).lower():
            c_total = index
            break

    all_rows = [row for candidate in doc["tables"] for row in candidate]
    po_number = label_value(all_rows, "PO No:")
    po_date = iso_date(label_value(all_rows, "PO Date:"))
    po_expiry = iso_date(label_value(all_rows, "PO Expiry Date:"))
    po_value = money(label_value(all_rows, "Total Amount (INR)"))

    lines = []
    for row in table[header_index + 1:]:
        cells = [cell(c) for c in row]
        if not cells or not cells[0].isdigit():
            continue
        lines.append(
            Line(
                sku_code=re.sub(r"\s+", "", cell(row[c_sku])) if c_sku is not None else "",
                description=cell(row[c_desc]) if c_desc is not None else "",
                quantity=number(row[c_qty]) if c_qty is not None else "",
                mrp=money(row[c_mrp]) if c_mrp is not None else "",
                unit_cost=money(row[c_unit]) if c_unit is not None else "",
                line_total=money(row[c_total]) if c_total is not None else "",
            )
        )

    # This buyer's POs carry no warehouse name, only a delivery address.
    city = city_from_address(cell_lines(doc["text"]))
    if not city:
        warnings.append("city not found in the delivery address")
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
        facility="",
        city=city,
        lines=lines,
        source_file=source_file,
        warnings=warnings,
    )
