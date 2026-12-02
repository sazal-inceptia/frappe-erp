import json
import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def after_install():
	from inceptia_erp.branding import setup_inceptia_branding
	from inceptia_erp.print_formats import setup_inceptia_print_formats
	from inceptia_erp.tax_setup import setup_inceptia_tax_defaults
	from inceptia_erp.workflows import setup_inceptia_workflows

	setup_task_checklist_field()
	setup_executive_dashboard_and_workspace()
	setup_inceptia_tax_defaults()
	setup_inceptia_print_formats()
	setup_inceptia_workflows()
	setup_inceptia_branding()
	frappe.db.commit()


def after_migrate():
	"""Ensure Inceptia ERP customizations, workflows, and print formats stay synced after migrate."""
	after_install()


def setup_task_checklist_field():
	custom_fields = {
		"Task": [
			{
				"fieldname": "custom_checklist_section",
				"fieldtype": "Section Break",
				"label": "Checklist & Sub-items",
				"insert_after": "description",
			},
			{
				"fieldname": "custom_checklist",
				"fieldtype": "Table",
				"label": "Checklist Items",
				"options": "Task Checklist Item",
				"insert_after": "custom_checklist_section",
			},
		]
	}
	create_custom_fields(custom_fields, ignore_validate=True)


def _ensure_number_card(
	name,
	document_type,
	function,
	aggregate_on=None,
	filters_json="[]",
	card_type="Document Type",
	method=None,
):
	if frappe.db.exists("Number Card", name):
		return
	doc = frappe.get_doc(
		{
			"doctype": "Number Card",
			"name": name,
			"label": name,
			"type": card_type,
			"document_type": document_type,
			"function": function,
			"aggregate_function_based_on": aggregate_on,
			"filters_json": filters_json,
			"method": method,
			"currency": "USD" if function == "Sum" or card_type == "Custom" else None,
			"is_public": 1,
			"show_percentage_stats": 0,
			"module": "Inceptia ERP",
		}
	)
	doc.insert(ignore_permissions=True)


def setup_executive_dashboard_and_workspace():
	cards = [
		("Inceptia Total Sales", None, None, None, None, "Custom", "inceptia_erp.api.get_total_sales"),
		("Inceptia Total Purchases", "Purchase Invoice", "Sum", "grand_total", '[["Purchase Invoice","docstatus","=",1]]'),
		("Inceptia Operational Expenses", "Operational Expense Entry", "Sum", "amount", '[["Operational Expense Entry","docstatus","=",1]]'),
		("Inceptia Open Tasks", "Task", "Count", None, '[["Task","status","in",["Open","Working","Overdue"]]]'),
		("Inceptia Active Employees", "Employee", "Count", None, '[["Employee","status","=","Active"]]'),
		("Inceptia Sanctioned Loans", "Loan", "Sum", "loan_amount", '[["Loan","docstatus","=",1]]'),
	]
	for args in cards:
		_ensure_number_card(*args)

	if not frappe.db.exists("Dashboard", "Inceptia Executive"):
		dash = frappe.get_doc(
			{
				"doctype": "Dashboard",
				"dashboard_name": "Inceptia Executive",
				"module": "Inceptia ERP",
				"is_standard": 0,
				"cards": [{"card": c[0]} for c in cards],
				"charts": [
					{"chart": "Profit and Loss", "width": "Full"},
					{"chart": "Sales Order Trends", "width": "Half"},
					{"chart": "Purchase Order Trends", "width": "Half"},
				],
			}
		)
		dash.insert(ignore_permissions=True)

	if not frappe.db.exists("Workspace", "Inceptia Executive"):
		content = [
			{"id": "hdr1", "type": "header", "data": {"text": "<span class='h4'><b>Inceptia Executive Overview</b></span>", "col": 12}},
			{"id": "nc1", "type": "number_card", "data": {"number_card_name": "Inceptia Total Sales", "col": 4}},
			{"id": "nc2", "type": "number_card", "data": {"number_card_name": "Inceptia Total Purchases", "col": 4}},
			{"id": "nc3", "type": "number_card", "data": {"number_card_name": "Inceptia Operational Expenses", "col": 4}},
			{"id": "nc4", "type": "number_card", "data": {"number_card_name": "Inceptia Open Tasks", "col": 4}},
			{"id": "nc5", "type": "number_card", "data": {"number_card_name": "Inceptia Active Employees", "col": 4}},
			{"id": "nc6", "type": "number_card", "data": {"number_card_name": "Inceptia Sanctioned Loans", "col": 4}},
			{"id": "ch1", "type": "chart", "data": {"chart_name": "Profit and Loss", "col": 12}},
			{"id": "hdr2", "type": "header", "data": {"text": "<span class='h4'><b>Commercial & Operational Shortcuts</b></span>", "col": 12}},
			{"id": "sc1", "type": "shortcut", "data": {"shortcut_name": "Operational Expense Entry", "col": 3}},
			{"id": "sc2", "type": "shortcut", "data": {"shortcut_name": "Cash Book", "col": 3}},
			{"id": "sc3", "type": "shortcut", "data": {"shortcut_name": "Bank Book", "col": 3}},
			{"id": "sc4", "type": "shortcut", "data": {"shortcut_name": "Team Productivity", "col": 3}},
			{"id": "sc5", "type": "shortcut", "data": {"shortcut_name": "Project Resource Allocation", "col": 3}},
			{"id": "sc6", "type": "shortcut", "data": {"shortcut_name": "Employee Document Record", "col": 3}},
			{"id": "sc7", "type": "shortcut", "data": {"shortcut_name": "Loan", "col": 3}},
			{"id": "sc8", "type": "shortcut", "data": {"shortcut_name": "Print Designer", "col": 3}},
		]
		ws = frappe.get_doc(
			{
				"doctype": "Workspace",
				"title": "Inceptia Executive",
				"label": "Inceptia Executive",
				"module": "Inceptia ERP",
				"icon": "chart",
				"public": 1,
				"is_hidden": 0,
				"sequence_id": 2.0,
				"content": json.dumps(content),
				"number_cards": [{"number_card_name": c[0], "label": c[0]} for c in cards],
				"charts": [{"chart_name": "Profit and Loss", "label": "Profit and Loss"}],
				"shortcuts": [
					{"label": "Operational Expense Entry", "type": "DocType", "link_to": "Operational Expense Entry"},
					{"label": "Cash Book", "type": "Report", "link_to": "Cash Book", "is_query_report": 1},
					{"label": "Bank Book", "type": "Report", "link_to": "Bank Book", "is_query_report": 1},
					{"label": "Team Productivity", "type": "Report", "link_to": "Team Productivity", "is_query_report": 1},
					{"label": "Project Resource Allocation", "type": "Report", "link_to": "Project Resource Allocation", "is_query_report": 1},
					{"label": "Employee Document Record", "type": "DocType", "link_to": "Employee Document Record"},
					{"label": "Loan", "type": "DocType", "link_to": "Loan"},
					{"label": "Print Designer", "type": "Page", "link_to": "print-designer"},
				],
			}
		)
		ws.insert(ignore_permissions=True)
