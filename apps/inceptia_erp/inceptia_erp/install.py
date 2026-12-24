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
	setup_quickbooks_accounting_workspace()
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
		if document_type and not frappe.db.get_value("Number Card", name, "document_type"):
			frappe.db.set_value("Number Card", name, "document_type", document_type, update_modified=False)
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


def setup_quickbooks_accounting_workspace():
	"""Create QuickBooks-style Accounting KPI cards and Workspace."""
	qb_cards = [
		("QB Bank & Cash Balance", "Account", None, None, None, "Custom", "inceptia_erp.api.get_qb_bank_balance"),
		("QB Net Profit (P&L)", "GL Entry", None, None, None, "Custom", "inceptia_erp.api.get_qb_net_profit"),
		("QB Unpaid Invoices", "Sales Invoice", None, None, None, "Custom", "inceptia_erp.api.get_qb_unpaid_invoices"),
		("QB Unpaid Bills", "Purchase Invoice", None, None, None, "Custom", "inceptia_erp.api.get_qb_unpaid_bills"),
	]
	for args in qb_cards:
		_ensure_number_card(*args)

	links = [
		{"type": "Card Break", "label": "Sales & Customers"},
		{"type": "Link", "label": "Invoices", "link_type": "DocType", "link_to": "Sales Invoice"},
		{"type": "Link", "label": "Customers", "link_type": "DocType", "link_to": "Customer"},
		{"type": "Link", "label": "Receive Payment", "link_type": "DocType", "link_to": "Payment Entry"},
		{"type": "Link", "label": "Customer Statement", "link_type": "DocType", "link_to": "Process Statement Of Accounts"},
		{"type": "Link", "label": "Customer Ledger", "link_type": "Report", "link_to": "Customer Ledger Summary", "is_query_report": 1},
		{"type": "Link", "label": "A/R Aging", "link_type": "Report", "link_to": "Accounts Receivable", "is_query_report": 1},
		{"type": "Card Break", "label": "Expenses & Vendors"},
		{"type": "Link", "label": "Bills", "link_type": "DocType", "link_to": "Purchase Invoice"},
		{"type": "Link", "label": "Vendors", "link_type": "DocType", "link_to": "Supplier"},
		{"type": "Link", "label": "Operational Expenses", "link_type": "DocType", "link_to": "Operational Expense Entry"},
		{"type": "Link", "label": "A/P Aging", "link_type": "Report", "link_to": "Accounts Payable", "is_query_report": 1},
		{"type": "Card Break", "label": "Banking & Reports"},
		{"type": "Link", "label": "Chart of Accounts", "link_type": "DocType", "link_to": "Account"},
		{"type": "Link", "label": "Bank Statement Import", "link_type": "DocType", "link_to": "Bank Statement Import"},
		{"type": "Link", "label": "Bank Reconciliation", "link_type": "DocType", "link_to": "Bank Reconciliation Tool"},
		{"type": "Link", "label": "Journal Entries", "link_type": "DocType", "link_to": "Journal Entry"},
		{"type": "Link", "label": "General Ledger", "link_type": "Report", "link_to": "General Ledger", "is_query_report": 1},
		{"type": "Link", "label": "Trial Balance", "link_type": "Report", "link_to": "Trial Balance", "is_query_report": 1},
		{"type": "Card Break", "label": "Products & Inventory"},
		{"type": "Link", "label": "Products / Items", "link_type": "DocType", "link_to": "Item"},
		{"type": "Link", "label": "Warehouses", "link_type": "DocType", "link_to": "Warehouse"},
		{"type": "Link", "label": "Stock Entry", "link_type": "DocType", "link_to": "Stock Entry"},
		{"type": "Link", "label": "Stock Balance", "link_type": "Report", "link_to": "Stock Balance", "is_query_report": 1},
		{"type": "Link", "label": "Stock Ledger", "link_type": "Report", "link_to": "Stock Ledger", "is_query_report": 1},
	]

	shortcuts = [
		{"label": "Create Invoice", "type": "DocType", "link_to": "Sales Invoice", "doc_view": "New"},
		{"label": "Record Bill", "type": "DocType", "link_to": "Purchase Invoice", "doc_view": "New"},
		{"label": "Receive / Pay Payment", "type": "DocType", "link_to": "Payment Entry", "doc_view": "New"},
		{"label": "Bank Deposit / Transfer", "type": "URL", "url": "/desk/accounting-hub/payment-entry/view/list?payment_type=Internal%20Transfer"},
		{"label": "Record Expense", "type": "DocType", "link_to": "Operational Expense Entry", "doc_view": "New"},
		{"label": "Bank Book", "type": "Report", "link_to": "Bank Book", "is_query_report": 1},
		{"label": "Cash Book", "type": "Report", "link_to": "Cash Book", "is_query_report": 1},
		{"label": "Profit and Loss", "type": "Report", "link_to": "Profit and Loss Statement", "is_query_report": 1},
		{"label": "Balance Sheet", "type": "Report", "link_to": "Balance Sheet", "is_query_report": 1},
	]

	content = [
		{"id": "qbh1", "type": "header", "data": {"text": "<span class='h4'><b>Business Overview</b></span>", "col": 12}},
		{"id": "qbnc1", "type": "number_card", "data": {"number_card_name": "QB Bank & Cash Balance", "col": 3}},
		{"id": "qbnc2", "type": "number_card", "data": {"number_card_name": "QB Net Profit (P&L)", "col": 3}},
		{"id": "qbnc3", "type": "number_card", "data": {"number_card_name": "QB Unpaid Invoices", "col": 3}},
		{"id": "qbnc4", "type": "number_card", "data": {"number_card_name": "QB Unpaid Bills", "col": 3}},
		{"id": "qbch1", "type": "chart", "data": {"chart_name": "Profit and Loss", "col": 6}},
		{"id": "qbch2", "type": "chart", "data": {"chart_name": "Bank Balance", "col": 6}},
		{"id": "qbh2", "type": "header", "data": {"text": "<span class='h4'><b>Quick Actions (+ New)</b></span>", "col": 12}},
		{"id": "qbsc1", "type": "shortcut", "data": {"shortcut_name": "Create Invoice", "col": 3}},
		{"id": "qbsc2", "type": "shortcut", "data": {"shortcut_name": "Record Bill", "col": 3}},
		{"id": "qbsc3", "type": "shortcut", "data": {"shortcut_name": "Receive / Pay Payment", "col": 3}},
		{"id": "qbsc4", "type": "shortcut", "data": {"shortcut_name": "Record Expense", "col": 3}},
		{"id": "qbsc9", "type": "shortcut", "data": {"shortcut_name": "Bank Deposit / Transfer", "col": 3}},
		{"id": "qbsc5", "type": "shortcut", "data": {"shortcut_name": "Bank Book", "col": 3}},
		{"id": "qbsc6", "type": "shortcut", "data": {"shortcut_name": "Cash Book", "col": 3}},
		{"id": "qbsc7", "type": "shortcut", "data": {"shortcut_name": "Profit and Loss", "col": 3}},
		{"id": "qbsc8", "type": "shortcut", "data": {"shortcut_name": "Balance Sheet", "col": 3}},
		{"id": "qbh3", "type": "header", "data": {"text": "<span class='h4'><b>Customers, Vendors &amp; Banking</b></span>", "col": 12}},
		{"id": "qbc1", "type": "card", "data": {"card_name": "Sales & Customers", "col": 3}},
		{"id": "qbc2", "type": "card", "data": {"card_name": "Expenses & Vendors", "col": 3}},
		{"id": "qbc4", "type": "card", "data": {"card_name": "Products & Inventory", "col": 3}},
		{"id": "qbc3", "type": "card", "data": {"card_name": "Banking & Reports", "col": 3}},
	]

	if frappe.db.exists("Workspace", "Accounting Hub"):
		ws = frappe.get_doc("Workspace", "Accounting Hub")
		ws.links = []
		for row in links:
			ws.append("links", row)
		ws.shortcuts = []
		for row in shortcuts:
			ws.append("shortcuts", row)
		ws.content = json.dumps(content)
		ws.save(ignore_permissions=True)
		setup_quickbooks_accounting_permissions()
		return

	ws = frappe.get_doc(
		{
			"doctype": "Workspace",
			"title": "Accounting Hub",
			"label": "Accounting Hub",
			"module": "Accounts",
			"icon": "accounting",
			"public": 1,
			"is_hidden": 0,
			"sequence_id": 5.0,
			"content": json.dumps(content),
			"number_cards": [{"number_card_name": c[0], "label": c[0]} for c in qb_cards],
			"charts": [
				{"chart_name": "Profit and Loss", "label": "Profit and Loss"},
				{"chart_name": "Bank Balance", "label": "Bank Balance"},
			],
			"shortcuts": shortcuts,
			"links": links,
		}
	)
	ws.insert(ignore_permissions=True)
	setup_quickbooks_accounting_permissions()


def setup_quickbooks_accounting_permissions():
	"""Ensure Accounts Manager / Accounts User have full access to QuickBooks View tools."""
	from frappe.permissions import add_permission, update_permission_property

	grants = [
		("Bank Statement Import", "Accounts Manager", {"read": 1, "write": 1, "create": 1, "delete": 1}),
		("Bank Statement Import", "Accounts User", {"read": 1, "write": 1, "create": 1}),
		("Bank Reconciliation Tool", "Accounts Manager", {"read": 1, "write": 1, "create": 1}),
		("Bank Reconciliation Tool", "Accounts User", {"read": 1, "write": 1, "create": 1}),
		("Customer", "Accounts Manager", {"read": 1, "write": 1, "create": 1}),
		("Supplier", "Accounts Manager", {"read": 1, "write": 1, "create": 1}),
		("Item", "Accounts Manager", {"read": 1, "write": 1, "create": 1}),
		("Warehouse", "Accounts Manager", {"read": 1, "write": 1, "create": 1}),
		("Stock Entry", "Accounts Manager", {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1}),
		("Bin", "Accounts Manager", {"read": 1}),
		("Page", "Accounts Manager", {"read": 1}),
		("Page", "Accounts User", {"read": 1}),
		("Stock Settings", "Accounts Manager", {"read": 1}),
		("Selling Settings", "Accounts Manager", {"read": 1}),
	]
	setup_quickbooks_accountant_role()

	for doctype, role, perms in grants:
		if not frappe.db.exists("DocType", doctype) or not frappe.db.exists("Role", role):
			continue
		add_permission(doctype, role, 0)
		for key, val in perms.items():
			update_permission_property(doctype, role, 0, key, val)

	qb_extra_for_role = [
		("Bank Statement Import", {"read": 1, "write": 1, "create": 1, "delete": 1}),
		("Bank Reconciliation Tool", {"read": 1, "write": 1, "create": 1}),
		("Customer", {"read": 1, "write": 1, "create": 1}),
		("Supplier", {"read": 1, "write": 1, "create": 1}),
		("Item", {"read": 1, "write": 1, "create": 1}),
		("Warehouse", {"read": 1, "write": 1, "create": 1}),
		("Stock Entry", {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1}),
		("Stock Ledger Entry", {"read": 1}),
		("Bin", {"read": 1}),
		("Page", {"read": 1}),
		("Number Card", {"read": 1}),
		("Stock Settings", {"read": 1}),
		("Selling Settings", {"read": 1}),
	]
	for doctype, perms in qb_extra_for_role:
		if not frappe.db.exists("DocType", doctype):
			continue
		add_permission(doctype, "Accounts & Inventory", 0)
		for key, val in perms.items():
			update_permission_property(doctype, "Accounts & Inventory", 0, key, val)

	if frappe.db.exists("User", "accounts@inceptia.tech"):
		if frappe.db.exists("Company", "Inceptia Technologies Limited"):
			frappe.defaults.set_user_default("Company", "Inceptia Technologies Limited", user="accounts@inceptia.tech")
		acc_user = frappe.get_doc("User", "accounts@inceptia.tech")
		changed = False
		if any(r.role == "Purchase Manager" for r in acc_user.roles):
			acc_user.roles = [r for r in acc_user.roles if r.role != "Purchase Manager"]
			changed = True
		if not any(r.role == "Accounts & Inventory" for r in acc_user.roles):
			acc_user.append("roles", {"role": "Accounts & Inventory"})
			changed = True
		if changed:
			acc_user.save(ignore_permissions=True)


def setup_quickbooks_accountant_role():
	"""Create reusable 'Accounts & Inventory' Role and Role Profile with all Accounts + Inventory permissions."""
	from frappe.permissions import add_permission, update_permission_property

	role_name = "Accounts & Inventory"
	if not frappe.db.exists("Role", role_name):
		frappe.get_doc({"doctype": "Role", "role_name": role_name, "desk_access": 1}).insert(
			ignore_permissions=True
		)

	# Copy standard Accounts Manager level-0 read permissions onto QuickBooks Accountant
	perm_keys = ("read", "write", "create", "delete", "submit", "cancel", "amend", "report", "export", "import", "print", "email", "share")
	acc_doctypes = set(
		frappe.get_all("DocPerm", filters={"role": "Accounts Manager", "permlevel": 0, "read": 1}, pluck="parent")
		+ frappe.get_all("Custom DocPerm", filters={"role": "Accounts Manager", "permlevel": 0, "read": 1}, pluck="parent")
	)
	for dt in sorted(acc_doctypes):
		if not frappe.db.exists("DocType", dt):
			continue
		if frappe.db.exists("Custom DocPerm", {"parent": dt, "role": role_name, "permlevel": 0}):
			continue
		meta = frappe.get_meta(dt)
		am_perm = next((p for p in meta.permissions if p.role == "Accounts Manager" and (p.permlevel or 0) == 0 and p.read), None)
		if not am_perm:
			continue
		add_permission(dt, role_name, 0)
		for k in perm_keys:
			val = 1 if am_perm.get(k) else 0
			if val:
				update_permission_property(dt, role_name, 0, k, val)

	# Ensure QuickBooks Accountant can run all 11 QuickBooks Accounting & Inventory reports
	qb_reports = [
		"Customer Ledger Summary",
		"Bank Book",
		"Cash Book",
		"Profit and Loss Statement",
		"Balance Sheet",
		"Accounts Receivable",
		"Accounts Payable",
		"General Ledger",
		"Trial Balance",
		"Stock Balance",
		"Stock Ledger",
	]
	for rpt_name in qb_reports:
		if not frappe.db.exists("Report", rpt_name):
			continue
		if not frappe.db.exists("Has Role", {"parent": rpt_name, "parenttype": "Report", "role": role_name}):
			frappe.get_doc(
				{
					"doctype": "Has Role",
					"parent": rpt_name,
					"parenttype": "Report",
					"parentfield": "roles",
					"role": role_name,
				}
			).db_insert()

	# Create Role Profile 'Accounts & Inventory' for 1-click user assignment
	profile_roles = ["Accounts & Inventory", "Accounts Manager", "Accounts User"]
	if not frappe.db.exists("Role Profile", role_name):
		frappe.get_doc(
			{
				"doctype": "Role Profile",
				"role_profile": role_name,
				"roles": [{"role": r} for r in profile_roles],
			}
		).insert(ignore_permissions=True)
