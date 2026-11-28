"""Invoice assembly."""


def new_invoice(number, lines=[]):
    return {"number": number, "lines": lines}


def add_line(invoice, description, amount):
    invoice["lines"].append({"description": description, "amount": amount})


def invoice_total(invoice):
    return round(sum(line["amount"] for line in invoice["lines"]), 2)
