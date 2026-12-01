"""EMD, Bid Bond & Performance Guarantee Expiry Script Report."""

import frappe
from frappe import _
from frappe.utils import date_diff, getdate, nowdate


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Tender ID"), "fieldname": "tender", "fieldtype": "Link", "options": "Tender", "width": 140},
		{"label": _("Tender Title"), "fieldname": "tender_title", "fieldtype": "Data", "width": 190},
		{"label": _("Security Type"), "fieldname": "security_type", "fieldtype": "Data", "width": 170},
		{"label": _("Mode"), "fieldname": "mode", "fieldtype": "Data", "width": 110},
		{"label": _("Bank"), "fieldname": "bank_name", "fieldtype": "Data", "width": 130},
		{"label": _("Instrument No"), "fieldname": "instrument_no", "fieldtype": "Data", "width": 120},
		{"label": _("Amount"), "fieldname": "amount", "fieldtype": "Currency", "width": 120},
		{"label": _("Expiry Date"), "fieldname": "expiry_date", "fieldtype": "Date", "width": 105},
		{"label": _("Days Left"), "fieldname": "days_left", "fieldtype": "Int", "width": 90},
		{"label": _("Release Status"), "fieldname": "release_status", "fieldtype": "Data", "width": 110},
	]

	t_filters = {}
	if filters.get("company"):
		t_filters["company"] = filters["company"]

	tenders = {
		t.name: t.tender_title
		for t in frappe.get_all("Tender", filters=t_filters, fields=["name", "tender_title"])
	}
	if not tenders:
		return columns, []

	deposits = frappe.get_all(
		"Tender Security Deposit",
		filters={"parent": ["in", list(tenders.keys())], "parenttype": "Tender"},
		fields=[
			"parent",
			"security_type",
			"mode",
			"bank_name",
			"instrument_no",
			"amount",
			"expiry_date",
			"release_status",
		],
		order_by="expiry_date asc",
	)

	today_date = getdate(nowdate())
	for d in deposits:
		d["tender"] = d.pop("parent")
		d["tender_title"] = tenders.get(d["tender"], "")
		d["days_left"] = date_diff(d["expiry_date"], today_date) if d.get("expiry_date") else None

	return columns, deposits
