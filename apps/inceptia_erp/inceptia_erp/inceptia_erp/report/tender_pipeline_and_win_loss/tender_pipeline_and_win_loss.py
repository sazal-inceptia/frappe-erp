"""Tender Pipeline and Win/Loss Analysis Script Report."""

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Tender ID"), "fieldname": "name", "fieldtype": "Link", "options": "Tender", "width": 140},
		{"label": _("Tender Type"), "fieldname": "tender_type", "fieldtype": "Data", "width": 170},
		{"label": _("Reference"), "fieldname": "tender_reference", "fieldtype": "Data", "width": 140},
		{"label": _("Title"), "fieldname": "tender_title", "fieldtype": "Data", "width": 220},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 120},
		{"label": _("Deadline"), "fieldname": "submission_deadline", "fieldtype": "Datetime", "width": 150},
		{"label": _("Estimated Value"), "fieldname": "estimated_value", "fieldtype": "Currency", "width": 130},
		{"label": _("Quoted / Awarded"), "fieldname": "quoted_value", "fieldtype": "Currency", "width": 140},
	]

	query_filters = {}
	if filters.get("company"):
		query_filters["company"] = filters["company"]
	if filters.get("tender_type"):
		query_filters["tender_type"] = filters["tender_type"]

	rows = frappe.get_all(
		"Tender",
		filters=query_filters,
		fields=[
			"name",
			"tender_type",
			"tender_reference",
			"tender_title",
			"status",
			"submission_deadline",
			"estimated_value",
			"quoted_value",
		],
		order_by="creation desc",
	)
	return columns, rows
