# po-to-csv

Reads a purchase-order PDF from Instamart, Zepto or FirstClub and writes the
fields a dispatch tracker needs as CSV: PO number, platform, facility, city,
PO date, PO expiry, PO value, and one row per SKU line with its code,
description and quantity.

Quick-commerce POs arrive as PDFs, one per PO, several a day. Retyping them
into a tracker is slow and easy to get wrong. This does the reading.

## Install

Python 3.9 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The only dependency is [pdfplumber](https://github.com/jsvine/pdfplumber),
which reads the PDF's text and its ruled tables. No paid services, no network
calls, nothing leaves your machine.

## Run

```bash
# one row per SKU line, printed to stdout
python -m po_to_csv samples/instamart_sample.pdf

# several POs at once, written to a file
python -m po_to_csv ~/po/*.pdf --out rows.csv

# one row per PO instead of one row per SKU line
python -m po_to_csv samples/zepto_sample.pdf --po-only

# JSON instead of CSV, for scripting
python -m po_to_csv samples/firstclub_sample.pdf --json
```

There are three sample POs in `samples/`, one per platform, so you can try it
without any real paperwork.

### Columns

One row per SKU line (`--po-only` drops the last six):

| column | meaning |
| --- | --- |
| `po_number` | as printed on the PO |
| `platform` | `Instamart`, `Zepto` or `FirstClub` |
| `facility` | warehouse or FC name from the delivery address |
| `city` | city of that facility (see the caveat below) |
| `po_date` | PO date, `YYYY-MM-DD` |
| `po_expiry` | PO expiry date, `YYYY-MM-DD` |
| `po_value` | grand total in INR, exactly as the PO prints it |
| `sku_code` | buyer's material / item code |
| `description` | item description, wrapped lines joined |
| `quantity` | ordered units |
| `mrp` | MRP per unit |
| `unit_cost` | unit cost before tax |
| `line_total` | line total including tax |
| `source_file` | the PDF the row came from |

## What it reads

The parsers look for the structural signature of each buyer's template, not
the file name, so a renamed file still parses:

- **Instamart** (Scootsy) POs: a `PO No :` detail block, and an item table with
  `Item Code` / `Item Desc` / `HSN Code` / `Qty` / `MRP` / `Unit Base Cost`.
- **Zepto** POs: `PO No:` label grid, and an item table with `Material Code` /
  `Item Description` / `SKU Code` / `EAN No` / `Quantity` / `MRP/RSP`.
- **FirstClub** POs: `PO No:` label grid, and an item table with `COO` and
  `SKU Code` columns.

Line items that run onto a second page are picked up from the following pages.

## What it does not do

- **No OCR.** The PDF must contain real text. A scan or a photo of a PO will
  fail with "unrecognised purchase order layout".
- **Only these three templates.** If a buyer changes its layout, the matching
  parser needs updating. An unknown layout fails loudly rather than guessing at
  numbers.
- **The city is a heuristic.** It comes from the facility code first
  (`BLR` → Bengaluru, `CHN` → Chennai, `GUR` → Gurugram) and from the address
  text second. Instamart's PDFs print "Bangalore" for the BLR facility, so the
  CSV will say Bengaluru; if you need the printed wording, change
  `CITY_BY_PREFIX` in `po_to_csv/common.py`.
- **FirstClub POs carry no warehouse name**, so `facility` is empty for them and
  only the city is filled.
- **No arithmetic is done on money.** `line_total` and `po_value` are copied as
  printed, tax included. Nothing is recomputed and nothing is validated against
  the tax columns.
- **No dedupe, no portal login, no sheet writing.** It reads PDFs and prints
  rows; storing them is your job.
- **INR only.** No currency conversion, no other country's tax format.

## Tests

```bash
python -m unittest discover -s tests
```

The tests run the three samples and check the header fields, the line items and
that each PO's line totals add up to its printed total.

## Samples

Everything in `samples/` is invented: fake vendor, fake GSTINs, fake SKU codes
and fake amounts. `tools/make_samples.py` regenerates them with
[reportlab](https://www.reportlab.com/) (`pip install reportlab`), which is not
needed to run the tool.

## Licence

MIT. See [LICENSE](LICENSE).
