"""Tender Comparative Statement (CS) Script Report for Buying Tenders."""

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Tender ID"), "fieldname": "tender", "fieldtype": "Link", "options": "Tender", "width": 140},
		{"label": _("Tender Title"), "fieldname": "tender_title", "fieldtype": "Data", "width": 200},
		{"label": _("Supplier"), "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 170},
		{"label": _("Rank"), "fieldname": "rank", "fieldtype": "Int", "width": 70},
		{"label": _("Qualified"), "fieldname": "is_technically_qualified", "fieldtype": "Check", "width": 80},
		{"label": _("Tech Score"), "fieldname": "technical_score", "fieldtype": "Float", "width": 95},
		{"label": _("Quoted Amount"), "fieldname": "quoted_amount", "fieldtype": "Currency", "width": 130},
		{"label": _("Delivery Days"), "fieldname": "delivery_days", "fieldtype": "Int", "width": 100},
		{"label": _("Awarded"), "fieldname": "is_selected", "fieldtype": "Check", "width": 80},
	]

	t_filters = {"tender_type": "Buying (Vendor Tender)"}
	if filters.get("company"):
		t_filters["company"] = filters["company"]
	if filters.get("tender"):
		t_filters["name"] = filters["tender"]

	tenders = {
		t.name: t.tender_title
		for t in frappe.get_all("Tender", filters=t_filters, fields=["name", "tender_title"])
	}
	if not tenders:
		return columns, []

	bids = frappe.get_all(
		"Tender Vendor Bid",
		filters={"parent": ["in", list(tenders.keys())], "parenttype": "Tender"},
		fields=[
			"parent",
			"supplier",
			"rank",
			"is_technically_qualified",
			"technical_score",
			"quoted_amount",
			"delivery_days",
			"is_selected",
		],
		order_by="parent asc, rank asc, quoted_amount asc",
	)
	for b in bids:
		b["tender"] = b.pop("parent")
		b["tender_title"] = tenders.get(b["tender"], "")

	return columns, bids
