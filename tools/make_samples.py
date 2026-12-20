"""Build the anonymised sample POs in samples/.

These are made-up documents, not real purchase orders: every name, GSTIN, SKU
code, quantity and amount below is invented. They exist so someone who clones
the repo can run the tool without anyone's company data. Each one mirrors the
layout of the platform it imitates: same detail labels, same item headers, same
totals block.

Run:  python tools/make_samples.py
"""

import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLES = os.path.join(HERE, "samples")

CELL = ParagraphStyle("cell", fontName="Helvetica", fontSize=6, leading=7)
HEAD = ParagraphStyle("head", fontName="Helvetica-Bold", fontSize=6, leading=7)


def P(text, style=CELL):
    return Paragraph(text, style)


def grid(rows, widths, repeat=0):
    table = Table(rows, colWidths=widths, repeatRows=repeat)
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    return table


def instamart(path):
    headers = ["S.<br/>No", "Item<br/>Code", "Item Desc", "HSN<br/>Code", "Qty", "MRP",
               "Unit<br/>Base<br/>Cost<br/>(INR)", "Taxable<br/>Value<br/>(INR)", "Total (INR)"]
    rows = [[P("Purchase Order", HEAD)] + [""] * 8, [""] * 9]
    rows.append(
        [
            P("Vendor Name :<br/>Sample Foods Private Limited<br/>"
              "1 Example Street, Chennai, Tamil Nadu, 600001<br/>"
              "GSTIN :29AAAAA0000A1Z5<br/>PAN :AAAAA0000A<br/>Contact :9000000000"),
            "", "", "", "", "", "", "", "",
            P("PO No : SAMPO900001<br/>PO Date : Feb 3, 2026<br/>"
              "PO Release Date : Feb 3, 2026<br/>Payment Terms : 30 Days<br/>"
              "Expected Delivery Date: Feb 10, 2026<br/>PO Expiry Date: Feb 12, 2026<br/>"
              "Reference PO Code:"),
        ]
    )
    rows.append([""] * 9)
    rows.append([P("Billing Address")] + [""] * 7 + [P("Shipping Address")])
    rows.append(
        [
            P("SAMPLE LOGISTICS LIMITED<br/>BLR Ecom9, Plot 1, Example Industrial Area<br/>"
              "Bengaluru, Karnataka, 560001<br/>sample@example.com<br/>GSTIN :29BBBBB0000B1Z5"),
            "", "", "", "", "", "", "",
            P("SAMPLE LOGISTICS LIMITED<br/>BLR Ecom9, Plot 1, Example Industrial Area<br/>"
              "Bengaluru, Karnataka, 560001<br/>sample@example.com<br/>GSTIN :29BBBBB0000B1Z5"),
        ]
    )
    rows.append([""] * 9)
    rows.append([P(h, HEAD) for h in headers])
    items = [
        ("1", "100001", "Sample Foods Plain Banana Chips 90.00 g", "21069099", "120", "100.00", "50.00", "6000.00", "6300.00"),
        ("2", "100002", "Sample Foods Masala Murukku 150.00 g", "21069099", "240", "80.00", "40.00", "9600.00", "10080.00"),
    ]
    for item in items:
        rows.append([P(value) for value in item])
    rows.append([P(""), P(""), P(""), P(""), P(""), P(""), P("Total"), P("15600.00"), P("16380.00")])
    rows.append([""] * 8 + [P("Total Amount (INR) 15600.00<br/>GST Compensation Cess 0.00<br/>"
                             "GST Additional Cess 0.00<br/>Total Tax (INR) 780.00<br/>"
                             "Grand Total (INR) 16380.00")])
    rows.append([P("Amount in Words :")] + [""] * 8)
    widths = [12 * mm, 18 * mm, 62 * mm, 24 * mm, 14 * mm, 18 * mm, 22 * mm, 24 * mm, 46 * mm]
    SimpleDocTemplate(path, pagesize=landscape(A4)).build([grid(rows, widths)])


def zepto(path):
    headers = ["Sr.", "Material Code", "Item Description", "SKU Code", "HSN Code", "EAN No",
               "Quantity", "MRP/RSP", "Unit Base<br/>Cost", "Taxable<br/>Value INR", "Total(INR)"]
    rows = [[P("Purchase Order", HEAD)] + [""] * 10]
    details = [
        ("Name:", "Sample Foods Private Limited"),
        ("Address:", "1 Example Street, Chennai, Tamil Nadu"),
        ("Postal Code:", "600001"),
        ("GSTIN:", "29AAAAA0000A1Z5"),
        ("PO No:", "P9000001"),
        ("PO Date:", "2026-02-03"),
        ("PO Release Date:", "2026-02-03"),
        ("Payment Terms:", ""),
        ("Expected Delivery Date:", "2026-02-10"),
        ("PO Expiry Date:", "2027-01-20"),
    ]
    for label, value in details:
        rows.append([P(label), "", P(value)] + [""] * 8)
    rows.append([P("Billing Address")] + [""] * 9 + [P("Shipping Address")])
    rows.append(
        [
            P("Address:"), "", "",
            P("SAMPLE BUYER LIMITED<br/>CHN-DRY-MH1-SAMPLE (CHN001M)<br/>"
              "Plot 9, Example Road, Chennai, Tamil Nadu, 600052"), "", "", "", "", "", "",
            P("SAMPLE BUYER LIMITED<br/>CHN-DRY-MH1-SAMPLE (CHN001M)<br/>"
              "Plot 9, Example Road, Chennai, Tamil Nadu, 600052"),
        ]
    )
    rows.append([P(h, HEAD) for h in headers])
    items = [
        ("1", "90000001", "Sample Foods Nendran Chips | Original Style - 125 g",
         "1111aaaa-2222-bbbb-3333-cccc4444dddd", "21069099", "8900000000001",
         "80", "110.00", "55.00", "4400.00", "4620.00"),
        ("2", "90000002", "Sample Foods Spicy Thattai | Spl Nippat - 100 g",
         "2222bbbb-3333-cccc-4444-dddd5555eeee", "21069099", "8900000000002",
         "400", "80.00", "40.00", "16000.00", "16800.00"),
    ]
    for item in items:
        rows.append([P(value) for value in item])
    rows.append([P("Total Taxable Amount (INR)"), P("20400.00")] + [""] * 9)
    rows.append([P("Total Tax (INR)"), P("1020.00")] + [""] * 9)
    rows.append([P("Total Amount (INR)"), P("21420.00")] + [""] * 9)
    rows.append([P("Amount in Words : Twenty One Thousand Four Hundred Twenty Only")] + [""] * 10)
    widths = [10 * mm, 26 * mm, 60 * mm, 40 * mm, 20 * mm, 26 * mm, 18 * mm, 18 * mm, 20 * mm, 24 * mm, 22 * mm]
    SimpleDocTemplate(path, pagesize=landscape(A4)).build([grid(rows, widths)])


def firstclub(path):
    flow = []
    head = grid([[P("Date"), P("2026-02-03")]], [40 * mm, 60 * mm])
    flow.append(head)
    detail_rows = [[P("PO No:"), P("PO-900001-SAMPLE01")],
                   [P("PO Date:"), P("2026-02-03")],
                   [P("PO Release Date:"), P("2026-02-03")],
                   [P("Payment Terms:"), P("As per agreed terms")],
                   [P("Expected Delivery<br/>Date:"), P("2026-02-10")],
                   [P("PO Expiry Date:"), P("2027-01-20")]]
    flow.append(grid(detail_rows, [40 * mm, 60 * mm]))
    address = ("Buyer Name: Sample Buyer PVT. LTD<br/>"
               "Plot 7, Example Nagar, HYDERABAD TELANGANA Pin code- 500078")
    flow.append(
        grid([[P("Billing Address"), P("Shipping Address")], [P(address), P(address)]],
             [80 * mm, 80 * mm])
    )
    headers = ["Sr.", "Item Description", "SKU Code", "HSN", "COO", "Qty", "MRP",
               "Unit Cost", "Taxable<br/>Value", "CGST", "SGST", "IGST", "CESS", "Total"]
    rows = [[P(h, HEAD) for h in headers]]
    rows.append([P("1"), P("Sample Foods Original Paalkova"), P("SKU900001<br/>01"), P("21069099"),
                 P("Nil"), P("200.00"), P("149.00"), P("86.85"), P("17370.00"), P("0.00"),
                 P("0.00"), P("868.50"), P("0.00"), P("18238.50")])
    rows.append([P("2"), P("Sample Foods Cashew Macaroons"), P("SKU900002<br/>02"), P("210690"),
                 P("Nil"), P("80.00"), P("149.00"), P("86.85"), P("6948.00"), P("0.00"),
                 P("0.00"), P("347.40"), P("0.00"), P("7295.40")])
    widths = [8 * mm, 55 * mm, 22 * mm, 18 * mm, 10 * mm, 14 * mm, 14 * mm, 16 * mm,
              18 * mm, 14 * mm, 14 * mm, 14 * mm, 12 * mm, 18 * mm]
    flow.append(grid(rows, widths, repeat=1))
    flow.append(grid([[P("Total Amount (INR)"), P("25533.90")],
                      [P("Grand Total (INR)"), P("25533.90")]], [40 * mm, 40 * mm]))
    SimpleDocTemplate(path, pagesize=landscape(A4)).build(flow)


if __name__ == "__main__":
    os.makedirs(SAMPLES, exist_ok=True)
    instamart(os.path.join(SAMPLES, "instamart_sample.pdf"))
    zepto(os.path.join(SAMPLES, "zepto_sample.pdf"))
    firstclub(os.path.join(SAMPLES, "firstclub_sample.pdf"))
    print("samples written to", SAMPLES)
