"""Whitelisted API endpoints for Inceptia ERP."""

import frappe


@frappe.whitelist()
def get_total_sales():
	"""Return total submitted Sales Invoice grand_total for Executive KPI card."""
	res = frappe.get_list(
		"Sales Invoice",
		fields=[{"SUM": "grand_total", "as": "total"}],
		filters=[["Sales Invoice", "docstatus", "=", 1]],
		order_by=None,
	)
	total = float((res[0].get("total") if res else 0) or 0)
	return {
		"value": total,
		"fieldtype": "Currency",
		"route_options": {"docstatus": 1},
		"route": ["List", "Sales Invoice"],
	}


@frappe.whitelist()
def get_total_outgoing_bills(filters=None):
	"""Return total submitted Sales Invoice base_net_total for Accounts Dashboard KPI card."""
	res = frappe.get_list(
		"Sales Invoice",
		fields=[{"SUM": "base_net_total", "as": "total"}],
		filters=[["Sales Invoice", "docstatus", "=", 1]],
		order_by=None,
	)
	total = float((res[0].get("total") if res else 0) or 0)
	return {
		"value": total,
		"fieldtype": "Currency",
		"route_options": {"docstatus": 1},
		"route": ["List", "Sales Invoice"],
	}
