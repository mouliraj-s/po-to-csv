"""Data model for a parsed purchase order."""

from dataclasses import dataclass, field


@dataclass
class Line:
    """One SKU line on a purchase order."""

    sku_code: str
    description: str
    quantity: str = ""
    mrp: str = ""
    unit_cost: str = ""
    line_total: str = ""


@dataclass
class PurchaseOrder:
    """A purchase order reduced to the fields a tracker row needs."""

    po_number: str
    platform: str
    po_date: str = ""
    po_expiry: str = ""
    po_value: str = ""
    facility: str = ""
    city: str = ""
    lines: list = field(default_factory=list)
    source_file: str = ""
    warnings: list = field(default_factory=list)

    def as_po_row(self):
        return {
            "po_number": self.po_number,
            "platform": self.platform,
            "facility": self.facility,
            "city": self.city,
            "po_date": self.po_date,
            "po_expiry": self.po_expiry,
            "po_value": self.po_value,
            "line_count": str(len(self.lines)),
            "source_file": self.source_file,
        }

    def as_line_rows(self):
        out = []
        for line in self.lines:
            out.append(
                {
                    "po_number": self.po_number,
                    "platform": self.platform,
                    "facility": self.facility,
                    "city": self.city,
                    "po_date": self.po_date,
                    "po_expiry": self.po_expiry,
                    "po_value": self.po_value,
                    "sku_code": line.sku_code,
                    "description": line.description,
                    "quantity": line.quantity,
                    "mrp": line.mrp,
                    "unit_cost": line.unit_cost,
                    "line_total": line.line_total,
                    "source_file": self.source_file,
                }
            )
        return out
