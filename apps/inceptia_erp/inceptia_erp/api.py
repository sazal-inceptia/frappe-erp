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


@frappe.whitelist()
def get_qb_bank_balance(filters=None):
	"""Return total current balance across all Bank and Cash accounts."""
	res = frappe.db.sql(
		"""
		SELECT COALESCE(SUM(gle.debit - gle.credit), 0) AS balance
		FROM `tabGL Entry` gle
		INNER JOIN `tabAccount` acc ON acc.name = gle.account
		WHERE gle.is_cancelled = 0
		  AND acc.account_type IN ('Bank', 'Cash')
		""",
		as_dict=True,
	)
	total = float((res[0].get("balance") if res else 0) or 0)
	return {
		"value": total,
		"fieldtype": "Currency",
		"route": ["query-report", "Bank Book"],
	}


@frappe.whitelist()
def get_qb_net_profit(filters=None):
	"""Return net profit (Income - Expense) from GL Entries."""
	res = frappe.db.sql(
		"""
		SELECT COALESCE(SUM(
			CASE
				WHEN acc.root_type = 'Income' THEN (gle.credit - gle.debit)
				WHEN acc.root_type = 'Expense' THEN -(gle.debit - gle.credit)
				ELSE 0
			END
		), 0) AS net_profit
		FROM `tabGL Entry` gle
		INNER JOIN `tabAccount` acc ON acc.name = gle.account
		WHERE gle.is_cancelled = 0
		  AND acc.root_type IN ('Income', 'Expense')
		""",
		as_dict=True,
	)
	total = float((res[0].get("net_profit") if res else 0) or 0)
	return {
		"value": total,
		"fieldtype": "Currency",
		"route": ["query-report", "Profit and Loss Statement"],
	}


@frappe.whitelist()
def get_qb_unpaid_invoices(filters=None):
	"""Return total outstanding amount on submitted Sales Invoices."""
	res = frappe.get_list(
		"Sales Invoice",
		fields=[{"SUM": "outstanding_amount", "as": "total"}],
		filters=[["Sales Invoice", "docstatus", "=", 1], ["Sales Invoice", "outstanding_amount", ">", 0]],
		order_by=None,
	)
	total = float((res[0].get("total") if res else 0) or 0)
	return {
		"value": total,
		"fieldtype": "Currency",
		"route_options": {"docstatus": 1, "outstanding_amount": [">", 0]},
		"route": ["List", "Sales Invoice"],
	}


@frappe.whitelist()
def get_qb_unpaid_bills(filters=None):
	"""Return total outstanding amount on submitted Purchase Invoices."""
	res = frappe.get_list(
		"Purchase Invoice",
		fields=[{"SUM": "outstanding_amount", "as": "total"}],
		filters=[["Purchase Invoice", "docstatus", "=", 1], ["Purchase Invoice", "outstanding_amount", ">", 0]],
		order_by=None,
	)
	total = float((res[0].get("total") if res else 0) or 0)
	return {
		"value": total,
		"fieldtype": "Currency",
		"route_options": {"docstatus": 1, "outstanding_amount": [">", 0]},
		"route": ["List", "Purchase Invoice"],
	}
