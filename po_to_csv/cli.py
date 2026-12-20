"""Command line entry point: PO PDFs in, tracker rows out."""

import argparse
import csv
import json
import sys

from .extract import read_pdf
from .parsers import detect

LINE_COLUMNS = [
    "po_number", "platform", "facility", "city", "po_date", "po_expiry",
    "po_value", "sku_code", "description", "quantity", "mrp", "unit_cost",
    "line_total", "source_file",
]

PO_COLUMNS = [
    "po_number", "platform", "facility", "city", "po_date", "po_expiry",
    "po_value", "line_count", "source_file",
]


def parse_file(path):
    """Parse one PDF and return a PurchaseOrder, or raise ValueError."""
    doc = read_pdf(path)
    parser = detect(doc)
    if parser is None:
        raise ValueError(
            "unrecognised purchase order layout: no known platform signature found"
        )
    return parser.parse(doc, source_file=path)


def build_rows(paths, po_only=False):
    rows = []
    for path in paths:
        order = parse_file(path)
        for warning in order.warnings:
            print(f"warning: {path}: {warning}", file=sys.stderr)
        rows.extend(order.as_po_row() and ([order.as_po_row()] if po_only else order.as_line_rows()))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="po-to-csv",
        description="Read Instamart, Zepto or FirstClub purchase-order PDFs and "
                    "write tracker rows as CSV.",
    )
    parser.add_argument("pdf", nargs="+", help="one or more purchase-order PDFs")
    parser.add_argument("--out", "-o", help="write CSV here instead of stdout")
    parser.add_argument(
        "--po-only",
        action="store_true",
        help="one row per purchase order instead of one row per SKU line",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print JSON instead of CSV (useful for scripting)",
    )
    args = parser.parse_args(argv)

    try:
        rows = build_rows(args.pdf, po_only=args.po_only)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    columns = PO_COLUMNS if args.po_only else LINE_COLUMNS

    if args.json:
        payload = [{column: row[column] for column in columns} for row in rows]
        text = json.dumps(payload, indent=2)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as handle:
                handle.write(text + "\n")
        else:
            print(text)
        return 0

    if args.out:
        handle = open(args.out, "w", newline="", encoding="utf-8")
    else:
        handle = sys.stdout
    try:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    finally:
        if args.out:
            handle.close()
    return 0
