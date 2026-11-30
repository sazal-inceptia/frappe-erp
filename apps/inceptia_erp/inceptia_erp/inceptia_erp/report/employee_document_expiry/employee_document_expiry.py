import frappe
from frappe import _
from frappe.utils import date_diff, getdate, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	company = filters.get("company") or frappe.defaults.get_user_default("Company")

	columns = [
		{"label": _("Document ID"), "fieldname": "name", "fieldtype": "Link", "options": "Employee Document Record", "width": 150},
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 130},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 170},
		{"label": _("Document Type"), "fieldname": "document_type", "fieldtype": "Data", "width": 150},
		{"label": _("Document No"), "fieldname": "document_number", "fieldtype": "Data", "width": 140},
		{"label": _("Expiry Date"), "fieldname": "expiry_date", "fieldtype": "Date", "width": 110},
		{"label": _("Days Remaining"), "fieldname": "days_remaining", "fieldtype": "Int", "width": 120},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 120},
	]

	doc_filters = {"company": company} if company else {}
	rows = frappe.get_all(
		"Employee Document Record",
		filters=doc_filters,
		fields=["name", "employee", "employee_name", "document_type", "document_number", "expiry_date", "status"],
		order_by="expiry_date asc",
	)
	for r in rows:
		r["days_remaining"] = date_diff(getdate(r.expiry_date), getdate(today())) if r.expiry_date else None
	return columns, rows
