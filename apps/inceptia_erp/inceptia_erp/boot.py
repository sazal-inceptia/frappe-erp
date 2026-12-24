"""Boot session customizations for Inceptia ERP clean Desk layout."""

import frappe

HIDDEN_SUBMODULE_APPS = {
	"erpnext",
	"manufacturing",
	"assets",
	"recruitment",
	"performance",
	"payroll",
	"expense",
	"telephony",
}

CORE_APP_ORDER = {
	"inceptia_erp": 1,
	"accounting": 2,
	"crm": 3,
	"selling": 4,
	"buying": 5,
	"stock": 6,
	"projects": 7,
	"tender": 8,
	"hrms": 9,
	"lending": 10,
	"vat_compliance": 11,
	"helpdesk": 12,
	"insights": 13,
	"print_designer": 14,
	"frappe": 1000,
}

APP_TITLE_OVERRIDES = {
	"erpnext": "Core ERP",
	"selling": "Sales",
	"buying": "Purchase",
	"stock": "Inventory",
	"lending": "Loan Management",
	"vat_compliance": "VAT Compliance",
}

APP_ALLOWED_ROLES = {
	"inceptia_erp": {
		"System Manager",
		"Accounts Manager",
		"Accounts User",
		"HR Manager",
		"Projects Manager",
		"Boss Demo",
	},
	"accounting": {
		"System Manager",
		"Accounts Manager",
		"Accounts User",
		"Boss Demo",
	},
	"crm": {
		"System Manager",
		"Sales Manager",
		"Sales User",
		"Boss Demo",
	},
	"selling": {
		"System Manager",
		"Sales Manager",
		"Sales User",
		"Accounts Manager",
		"Accounts User",
		"Boss Demo",
	},
	"buying": {
		"System Manager",
		"Purchase Manager",
		"Purchase User",
		"Accounts Manager",
		"Accounts User",
		"Boss Demo",
	},
	"stock": {
		"System Manager",
		"Stock Manager",
		"Stock User",
		"Purchase Manager",
		"Sales Manager",
		"Boss Demo",
	},
	"projects": {
		"System Manager",
		"Projects Manager",
		"Projects User",
		"Boss Demo",
	},
	"tender": {
		"System Manager",
		"Sales Manager",
		"Sales User",
		"Purchase Manager",
		"Purchase User",
		"Boss Demo",
	},
	"hrms": {
		"System Manager",
		"HR Manager",
		"HR User",
		"Employee",
		"Boss Demo",
	},
	"lending": {
		"System Manager",
		"Loan Manager",
		"Loan Officer",
		"Accounts Manager",
		"Employee",
		"Boss Demo",
	},
	"helpdesk": {
		"System Manager",
		"Support Team",
		"Agent",
		"Agent Manager",
		"Employee",
		"Boss Demo",
	},
	"insights": {
		"System Manager",
		"Insights User",
		"Accounts Manager",
		"Projects Manager",
		"HR Manager",
		"Boss Demo",
	},
	"vat_compliance": {
		"System Manager",
		"Accounts Manager",
		"Accounts User",
		"Boss Demo",
	},
	"print_designer": {
		"System Manager",
		"Accounts Manager",
		"Sales Manager",
		"HR Manager",
		"Boss Demo",
	},
	"frappe": {
		"System Manager",
	},
}

APP_PRIMARY_MODULE = {
	"inceptia_erp": "Inceptia ERP",
	"accounting": "Accounts",
	"crm": "CRM",
	"selling": "Selling",
	"buying": "Buying",
	"stock": "Stock",
	"projects": "Projects",
	"tender": "Inceptia ERP",
	"hrms": "HR",
	"lending": "Loan Management",
	"vat_compliance": "VAT Compliance",
	"helpdesk": "Helpdesk",
	"insights": "Insights",
	"print_designer": "Print Designer",
}


def _get_blocked_modules(user: str, is_admin: bool) -> set[str]:
	if is_admin or user in ("Guest", "Administrator"):
		return set()
	return set(frappe.get_all("Block Module", filters={"parent": user}, pluck="module") or [])


def _is_accountant_only(user_roles: set[str], is_admin: bool, is_boss_demo: bool) -> bool:
	if is_admin or is_boss_demo:
		return False
	if "Accounts & Inventory" in user_roles:
		return True
	has_accounts = bool(user_roles & {"Accounts Manager", "Accounts User"})
	other_module_roles = {
		"Sales Manager",
		"Purchase Manager",
		"Stock Manager",
		"HR Manager",
		"Projects Manager",
		"Manufacturing Manager",
		"Loan Manager",
	}
	return has_accounts and not (user_roles & other_module_roles)


def _should_redirect_to_accounting_hub(user_roles: set[str], is_admin: bool, is_boss_demo: bool) -> bool:
	if is_admin or is_boss_demo:
		return False
	if _is_accountant_only(user_roles, is_admin, is_boss_demo):
		return True
	has_inventory = bool(user_roles & {"Stock Manager", "Stock User"})
	other_module_roles = {
		"Sales Manager",
		"Purchase Manager",
		"HR Manager",
		"Projects Manager",
		"Manufacturing Manager",
		"Loan Manager",
	}
	return has_inventory and not (user_roles & other_module_roles)


def boot_session(bootinfo):
	"""Keep only core modules on Main Desk and enforce role-based app visibility.

	Sub-modules (Accounting, Selling, Buying, Stock, CRM, Payroll, Recruitment, etc.)
	remain accessible from the leftmost icon rail (dock) inside Core ERP and HR & Payroll.
	"""
	app_data = bootinfo.get("app_data")
	if not app_data:
		return

	user = frappe.session.user
	user_roles = set(frappe.get_roles(user))
	is_admin = user == "Administrator" or "System Manager" in user_roles
	is_boss_demo = not is_admin and "Boss Demo" in user_roles
	is_accountant_only = _is_accountant_only(user_roles, is_admin, is_boss_demo)
	blocked_modules = _get_blocked_modules(user, is_admin)

	for app in app_data:
		app_name = app.get("app_name")

		if is_boss_demo:
			app["dock"] = []
			if app_name == "accounting":
				app["app_route"] = "/desk/dashboard-view/Accounts"

		if app_name in APP_TITLE_OVERRIDES:
			app["app_title"] = APP_TITLE_OVERRIDES[app_name]

		if app_name == "lending":
			if not app.get("dock"):
				app["dock"] = [
					{"link_type": "Sidebar", "link_to": "Loan Management", "url": None, "icon": "wallet-soft", "title": "Loan Management"},
					{"link_type": "Sidebar", "link_to": "Loan Origination", "url": None, "icon": "quality-seal-soft", "title": "Loan Origination"},
				]
		elif app_name == "vat_compliance":
			if not app.get("dock"):
				app["dock"] = [
					{"link_type": "Sidebar", "link_to": "VAT Compliance", "url": None, "icon": "receipt-card-soft", "title": "VAT Compliance"},
					{"link_type": "Sidebar", "link_to": "Smart Vat Challan (Beta)", "url": None, "icon": "storefront-soft", "title": "Smart Vat Challan (Beta)"},
				]
		elif app_name == "hrms" and not is_boss_demo:
			dock = list(app.get("dock") or [])
			if not any(d.get("link_to") == "Biometric Attendance" for d in dock):
				bio_entry = {
					"link_type": "Sidebar",
					"link_to": "Biometric Attendance",
					"url": None,
					"icon": "sliders-soft",
					"title": "Biometric (ADMS)",
				}
				shift_idx = next(
					(idx for idx, d in enumerate(dock) if d.get("link_to") == "Shift & Attendance"),
					len(dock) - 1,
				)
				dock.insert(shift_idx + 1, bio_entry)
				app["dock"] = dock
		elif app_name == "erpnext" and not is_boss_demo:
			if is_accountant_only:
				app["dock"] = []
			else:
				dock = list(app.get("dock") or [])
				if not any(d.get("link_to") == "Accounting Hub" for d in dock):
					dock.append(
						{
							"link_type": "Sidebar",
							"link_to": "Accounting Hub",
							"url": None,
							"icon": "calculator-soft",
							"title": "Accounting Hub",
						}
					)
				app["dock"] = dock

		if app_name in HIDDEN_SUBMODULE_APPS:
			app["on_apps_screen"] = False
			continue

		if is_accountant_only:
			app["dock"] = []
			if app_name == "accounting":
				app["app_route"] = "/desk/accounting-hub"
			else:
				app["on_apps_screen"] = False
				continue

		if app_name in CORE_APP_ORDER:
			app["sequence_id"] = CORE_APP_ORDER[app_name]

		allowed_roles = APP_ALLOWED_ROLES.get(app_name)
		if allowed_roles and not is_admin and not (user_roles & allowed_roles):
			app["on_apps_screen"] = False

		primary_module = APP_PRIMARY_MODULE.get(app_name)
		if primary_module and primary_module in blocked_modules:
			app["on_apps_screen"] = False

	if _should_redirect_to_accounting_hub(user_roles, is_admin, is_boss_demo):
		bootinfo["inceptia_default_route"] = "/desk/accounting-hub"
		if not bootinfo.get("home_page") or str(bootinfo.get("home_page")).startswith("/"):
			bootinfo["home_page"] = "desktop"

	if is_boss_demo:
		bootinfo["dock"] = {}
	elif is_accountant_only:
		bootinfo["dock"] = {}
		bootinfo["inceptia_accountant_only"] = True
	else:
		boot_dock = bootinfo.get("dock") or {}
		hrms_dock = boot_dock.get("hrms")
		if isinstance(hrms_dock, list) and not any(d.get("link_to") == "Biometric Attendance" for d in hrms_dock):
			shift_idx = next(
				(idx for idx, d in enumerate(hrms_dock) if d.get("link_to") == "Shift & Attendance"),
				len(hrms_dock) - 1,
			)
			hrms_dock.insert(
				shift_idx + 1,
				{
					"link_type": "Sidebar",
					"link_to": "Biometric Attendance",
					"url": None,
					"icon": "sliders-soft",
					"title": "Biometric (ADMS)",
					"hidden": 0,
				},
			)
		erp_dock = boot_dock.get("erpnext")
		if isinstance(erp_dock, list) and not any(d.get("link_to") == "Accounting Hub" for d in erp_dock):
			acc_idx = next(
				(idx for idx, d in enumerate(erp_dock) if d.get("link_to") == "Accounts"),
				0,
			)
			erp_dock.insert(
				acc_idx + 1,
				{
					"link_type": "Sidebar",
					"link_to": "Accounting Hub",
					"url": None,
					"icon": "calculator-soft",
					"title": "Accounting Hub",
					"hidden": 0,
				},
			)
		if is_accountant_only and isinstance(erp_dock, list):
			filtered_erp_dock = [
				d for d in erp_dock if d.get("link_to") in ("Accounting Hub", "Accounts")
			]
			filtered_erp_dock.sort(key=lambda d: 0 if d.get("link_to") == "Accounting Hub" else 1)
			boot_dock["erpnext"] = filtered_erp_dock

	app_data.sort(key=lambda entry: entry.get("sequence_id") or 100)

	module_sidebars = bootinfo.get("module_sidebars") or {}
	if is_boss_demo:
		accounts_sidebar = module_sidebars.get("Accounts")
		if accounts_sidebar and accounts_sidebar.get("items"):
			allowed_accounts_items = {
				("Dashboard", "Accounts"),
				("DocType", "Account"),
				("DocType", "Sales Invoice"),
				("DocType", "Purchase Invoice"),
			}
			accounts_sidebar["items"] = [
				item
				for item in accounts_sidebar["items"]
				if (item.get("link_type"), item.get("link_to")) in allowed_accounts_items
			]

	inceptia_sidebar = module_sidebars.get("Inceptia ERP")
	if inceptia_sidebar:
		if inceptia_sidebar.get("workspaces"):
			inceptia_sidebar["workspaces"] = [
				w for w in inceptia_sidebar["workspaces"] if w != "Tender Management"
			]
		if inceptia_sidebar.get("items"):
			excluded_links = {
				"Tender Management",
				"Tender",
				"Tender Pipeline and Win Loss",
				"Tender Comparative Statement",
				"Tender Security Expiry",
				"Biometric Device",
				"Biometric Punch Log",
				"Biometric Device Command",
				"Biometric Attendance Log",
				"Monthly Attendance Summary",
				"Early Leave and Absent Report",
			}
			inceptia_sidebar["items"] = [
				item
				for item in inceptia_sidebar["items"]
				if not (item.get("link_type") == "Dashboard" and item.get("link_to") == "Inceptia Executive")
				and item.get("link_to") not in excluded_links
			]

	if not is_boss_demo:
		accounts_std = module_sidebars.get("Accounts")
		if accounts_std and accounts_std.get("workspaces"):
			accounts_std["workspaces"] = [
				w for w in accounts_std["workspaces"] if w != "Accounting Hub"
			]
		if "Accounting Hub" not in module_sidebars:
			module_sidebars["Accounting Hub"] = {
				"name": "Accounting Hub",
				"module": "Accounts",
				"label": "Accounting Hub",
				"app": "erpnext",
				"header_icon": "calculator-soft",
				"module_onboarding": None,
				"customized": False,
				"computed": True,
				"workspaces": ["Accounting Hub"],
				"items": [
					{"key": "Link|Workspace|Accounting Hub||", "label": "Overview", "link_to": "Accounting Hub", "link_type": "Workspace", "type": "Link", "icon": "house"},
					{"key": "qb_sales_hdr", "label": "Sales & Customers", "type": "Section Break", "icon": "users", "collapsible": 1, "keep_closed": 1, "indent": 1},
					{"key": "Link|DocType|Sales Invoice||", "label": "Invoices", "link_to": "Sales Invoice", "link_type": "DocType", "type": "Link", "icon": "file-text", "child": 1},
					{"key": "Link|DocType|Customer||", "label": "Customers", "link_to": "Customer", "link_type": "DocType", "type": "Link", "icon": "users", "child": 1},
					{"key": "Link|DocType|Payment Entry||", "label": "Receive / Pay", "link_to": "Payment Entry", "link_type": "DocType", "type": "Link", "icon": "banknote", "child": 1, "route_options": '{"payment_type": ["in", ["Receive", "Pay"]]}'},
					{"key": "Link|DocType|Process Statement Of Accounts||", "label": "Customer Statement", "link_to": "Process Statement Of Accounts", "link_type": "DocType", "type": "Link", "icon": "file-spreadsheet", "child": 1},
					{"key": "Link|Report|Customer Ledger Summary||", "label": "Customer Ledger", "link_to": "Customer Ledger Summary", "link_type": "Report", "type": "Link", "icon": "book-open", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Sales Invoice"}},
					{"key": "qb_exp_hdr", "label": "Expenses & Vendors", "type": "Section Break", "icon": "wallet", "collapsible": 1, "keep_closed": 1, "indent": 1},
					{"key": "Link|DocType|Purchase Invoice||", "label": "Bills", "link_to": "Purchase Invoice", "link_type": "DocType", "type": "Link", "icon": "receipt-text", "child": 1},
					{"key": "Link|DocType|Supplier||", "label": "Vendors", "link_to": "Supplier", "link_type": "DocType", "type": "Link", "icon": "building-2", "child": 1},
					{"key": "Link|DocType|Operational Expense Entry||", "label": "Expenses", "link_to": "Operational Expense Entry", "link_type": "DocType", "type": "Link", "icon": "wallet", "child": 1},
					{"key": "qb_inv_hdr", "label": "Products & Inventory", "type": "Section Break", "icon": "package", "collapsible": 1, "keep_closed": 1, "indent": 1},
					{"key": "Link|DocType|Item||", "label": "Products / Items", "link_to": "Item", "link_type": "DocType", "type": "Link", "icon": "package", "child": 1},
					{"key": "Link|DocType|Warehouse||", "label": "Warehouses", "link_to": "Warehouse", "link_type": "DocType", "type": "Link", "icon": "warehouse", "child": 1},
					{"key": "Link|DocType|Stock Entry||", "label": "Stock Entry", "link_to": "Stock Entry", "link_type": "DocType", "type": "Link", "icon": "boxes", "child": 1},
					{"key": "Link|Report|Stock Balance||", "label": "Stock Balance", "link_to": "Stock Balance", "link_type": "Report", "type": "Link", "icon": "layers", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Stock Ledger Entry"}},
					{"key": "Link|Report|Stock Ledger||", "label": "Stock Ledger", "link_to": "Stock Ledger", "link_type": "Report", "type": "Link", "icon": "clipboard-list", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Stock Ledger Entry"}},
					{"key": "qb_bank_hdr", "label": "Banking & Accounting", "type": "Section Break", "icon": "landmark", "collapsible": 1, "keep_closed": 1, "indent": 1},
					{"key": "Link|DocType|Account||", "label": "Chart of Accounts", "link_to": "Account", "link_type": "DocType", "type": "Link", "icon": "vault", "child": 1},
					{"key": "Link|Report|Bank Book||", "label": "Bank Book", "link_to": "Bank Book", "link_type": "Report", "type": "Link", "icon": "landmark", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "GL Entry"}},
					{"key": "Link|Report|Cash Book||", "label": "Cash Book", "link_to": "Cash Book", "link_type": "Report", "type": "Link", "icon": "coins", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "GL Entry"}},
					{"key": "Link|DocType|Payment Entry|Transfer|", "label": "Bank Deposit / Transfer", "link_to": "Payment Entry", "link_type": "DocType", "type": "Link", "icon": "arrow-left-right", "child": 1, "route_options": '{"payment_type": "Internal Transfer"}'},
					{"key": "Link|DocType|Bank Statement Import||", "label": "Bank Statement Import", "link_to": "Bank Statement Import", "link_type": "DocType", "type": "Link", "icon": "upload", "child": 1},
					{"key": "Link|DocType|Bank Reconciliation Tool||", "label": "Bank Reconciliation", "link_to": "Bank Reconciliation Tool", "link_type": "DocType", "type": "Link", "icon": "circle-check", "child": 1},
					{"key": "Link|DocType|Journal Entry||", "label": "Journal Entries", "link_to": "Journal Entry", "link_type": "DocType", "type": "Link", "icon": "notebook-pen", "child": 1},
					{"key": "qb_rep_hdr", "label": "Reports", "type": "Section Break", "icon": "sheet", "collapsible": 1, "keep_closed": 1, "indent": 1},
					{"key": "Link|Report|Profit and Loss Statement||", "label": "Profit and Loss", "link_to": "Profit and Loss Statement", "link_type": "Report", "type": "Link", "icon": "trending-up", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "GL Entry"}},
					{"key": "Link|Report|Balance Sheet||", "label": "Balance Sheet", "link_to": "Balance Sheet", "link_type": "Report", "type": "Link", "icon": "scale", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "GL Entry"}},
					{"key": "Link|Report|Accounts Receivable||", "label": "A/R Aging", "link_to": "Accounts Receivable", "link_type": "Report", "type": "Link", "icon": "clock", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Sales Invoice"}},
					{"key": "Link|Report|Accounts Payable||", "label": "A/P Aging", "link_to": "Accounts Payable", "link_type": "Report", "type": "Link", "icon": "hourglass", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Purchase Invoice"}},
					{"key": "Link|Report|General Ledger||", "label": "General Ledger", "link_to": "General Ledger", "link_type": "Report", "type": "Link", "icon": "list", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "GL Entry"}},
					{"key": "Link|Report|Trial Balance||", "label": "Trial Balance", "link_to": "Trial Balance", "link_type": "Report", "type": "Link", "icon": "calculator", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "GL Entry"}},
				],
			}

	if not is_boss_demo and "Biometric Attendance" not in module_sidebars:
		module_sidebars["Biometric Attendance"] = {
			"name": "Biometric Attendance",
			"module": "HR",
			"label": "Biometric Attendance",
			"app": "hrms",
			"header_icon": "fingerprint",
			"module_onboarding": None,
			"customized": False,
			"computed": True,
			"workspaces": [],
			"items": [
				{"key": "Link|DocType|Biometric Device||", "label": "Biometric Device", "link_to": "Biometric Device", "link_type": "DocType", "type": "Link", "icon": "cpu"},
				{"key": "Link|DocType|Biometric Punch Log||", "label": "Biometric Punch Log", "link_to": "Biometric Punch Log", "link_type": "DocType", "type": "Link", "icon": "list"},
				{"key": "Link|DocType|Biometric Device Command||", "label": "Device Commands", "link_to": "Biometric Device Command", "link_type": "DocType", "type": "Link", "icon": "terminal"},
				{"key": "Link|DocType|Employee Checkin||", "label": "Employee Checkin", "link_to": "Employee Checkin", "link_type": "DocType", "type": "Link", "icon": "clock"},
				{"key": "bio_reports_hdr", "label": "Reports", "type": "Section Break", "collapsible": 1, "indent": 1},
				{"key": "Link|Report|Biometric Attendance Log||", "label": "Biometric Attendance Log", "link_to": "Biometric Attendance Log", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Biometric Punch Log"}},
				{"key": "Link|Report|Daily Check-In and Late Report||", "label": "Daily Check-In and Late Report", "link_to": "Daily Check-In and Late Report", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Biometric Punch Log"}},
				{"key": "Link|Report|Monthly Attendance Summary||", "label": "Monthly Attendance Summary", "link_to": "Monthly Attendance Summary", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Attendance"}},
				{"key": "Link|Report|Employee Monthly Attendance Details||", "label": "Employee Monthly Attendance Details", "link_to": "Employee Monthly Attendance Details", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Biometric Punch Log"}},
				{"key": "Link|Report|Early Leave and Absent Report||", "label": "Early Leave and Absent Report", "link_to": "Early Leave and Absent Report", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Attendance"}},
			],
		}

	if "Tender Management" not in module_sidebars:
		module_sidebars["Tender Management"] = {
			"name": "Tender Management",
			"module": "Inceptia ERP",
			"label": "Tender Management",
			"app": "inceptia_erp",
			"header_icon": "quality-seal-soft",
			"module_onboarding": None,
			"customized": False,
			"computed": True,
			"workspaces": ["Tender Management"],
			"items": [
				{"key": "Link|Workspace|Tender Management||", "label": "Home", "link_to": "Tender Management", "link_type": "Workspace", "type": "Link", "icon": "home"},
				{"key": "Link|DocType|Tender||", "label": "Tender", "link_to": "Tender", "link_type": "DocType", "type": "Link", "icon": "file"},
				{"key": "tender_reports_hdr", "label": "Reports", "type": "Section Break", "collapsible": 1, "indent": 1},
				{"key": "Link|Report|Tender Pipeline and Win Loss||", "label": "Tender Pipeline and Win Loss", "link_to": "Tender Pipeline and Win Loss", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Tender"}},
				{"key": "Link|Report|Tender Comparative Statement||", "label": "Tender Comparative Statement", "link_to": "Tender Comparative Statement", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Tender"}},
				{"key": "Link|Report|Tender Security Expiry||", "label": "Tender Security Expiry", "link_to": "Tender Security Expiry", "link_type": "Report", "type": "Link", "icon": "table", "child": 1, "report": {"report_type": "Script Report", "ref_doctype": "Tender"}},
			],
		}

	canonical_shell = bootinfo.get("canonical_shell") or {}
	if (canonical_shell.get("DocType") or {}).get("Tender"):
		canonical_shell["DocType"]["Tender"] = "Tender Management"
	for report_name in (
		"Tender Pipeline and Win Loss",
		"Tender Comparative Statement",
		"Tender Security Expiry",
	):
		if (canonical_shell.get("Report") or {}).get(report_name):
			canonical_shell["Report"][report_name] = "Tender Management"

	if not is_boss_demo:
		for dt_name in ("Biometric Device", "Biometric Punch Log", "Biometric Device Command"):
			if (canonical_shell.get("DocType") or {}).get(dt_name):
				canonical_shell["DocType"][dt_name] = "Biometric Attendance"
		for report_name in (
			"Biometric Attendance Log",
			"Daily Check-In and Late Report",
			"Monthly Attendance Summary",
			"Employee Monthly Attendance Details",
			"Early Leave and Absent Report",
		):
			if (canonical_shell.get("Report") or {}).get(report_name):
				canonical_shell["Report"][report_name] = "Biometric Attendance"

	if is_accountant_only:
		qb_sidebar = module_sidebars.get("Accounting Hub")
		bootinfo["module_sidebars"] = (
			{"Accounting Hub": qb_sidebar} if qb_sidebar else {}
		)
		allowed_reports = bootinfo.get("allowed_reports") or {}
		qb_extra_reports = {"Bank Book", "Cash Book", "Stock Balance", "Stock Ledger"}
		bootinfo["allowed_reports"] = {
			name: meta
			for name, meta in allowed_reports.items()
			if (meta or {}).get("module") == "Accounts" or name in qb_extra_reports
		}
		bootinfo["page_info"] = {}
		bootinfo["inceptia_allowed_search_doctypes"] = [
			"Sales Invoice",
			"Customer",
			"Payment Entry",
			"Process Statement Of Accounts",
			"Purchase Invoice",
			"Supplier",
			"Operational Expense Entry",
			"Item",
			"Warehouse",
			"Stock Entry",
			"Account",
			"Bank Account",
			"Bank Transaction",
			"Bank Statement Import",
			"Bank Reconciliation Tool",
			"Journal Entry",
			"Cost Center",
			"Mode of Payment",
			"Sales Taxes and Charges Template",
			"Purchase Taxes and Charges Template",
		]


def redirect_to_accounting_hub():
	"""Server-side 302 redirect so accounts/inventory users land directly on Accounting Hub without flashing Desktop."""
	req = getattr(frappe.local, "request", None)
	if not req or req.method != "GET":
		return
	if getattr(frappe.local, "is_ajax", False):
		return
	accept = req.headers.get("Accept") or ""
	if "text/html" not in accept:
		return
	path = (req.path or "").rstrip("/")
	if path not in ("", "/desk", "/app", "/desk/desktop", "/desk/home", "/desk/quickbooks-accounting"):
		return
	user = getattr(frappe.session, "user", None)
	if not user or user == "Guest":
		return
	user_roles = set(frappe.get_roles(user))
	is_admin = user == "Administrator" or "System Manager" in user_roles
	is_boss_demo = not is_admin and "Boss Demo" in user_roles
	if not _should_redirect_to_accounting_hub(user_roles, is_admin, is_boss_demo):
		return

	from werkzeug.routing.exceptions import RequestRedirect

	exc = RequestRedirect("/desk/accounting-hub")
	exc.code = 302
	raise exc


def on_session_creation(login_manager):
	"""Redirect accounts or inventory users straight to Accounting Hub on login."""
	user = frappe.session.user
	user_roles = set(frappe.get_roles(user))
	is_admin = user == "Administrator" or "System Manager" in user_roles
	is_boss_demo = not is_admin and "Boss Demo" in user_roles
	if _should_redirect_to_accounting_hub(user_roles, is_admin, is_boss_demo):
		frappe.local.flags.home_page = "/desk/accounting-hub"
		frappe.local.response["home_page"] = "/desk/accounting-hub"


@frappe.whitelist()
def get_apps():
	"""Return filtered, renamed, and role-scoped apps for SPA Apps switchers (Helpdesk/Insights)."""
	from frappe.apps import get_apps as _core_get_apps

	user = frappe.session.user
	user_roles = set(frappe.get_roles(user))
	is_admin = user == "Administrator" or "System Manager" in user_roles
	is_boss_demo = not is_admin and "Boss Demo" in user_roles
	is_accountant_only = _is_accountant_only(user_roles, is_admin, is_boss_demo)
	blocked_modules = _get_blocked_modules(user, is_admin)

	filtered = []
	for app in _core_get_apps() or []:
		app_name = app.get("name")
		if app_name in HIDDEN_SUBMODULE_APPS:
			continue

		if is_accountant_only and app_name != "accounting":
			continue

		allowed_roles = APP_ALLOWED_ROLES.get(app_name)
		if allowed_roles and not is_admin and not (user_roles & allowed_roles):
			continue

		primary_module = APP_PRIMARY_MODULE.get(app_name)
		if primary_module and primary_module in blocked_modules:
			continue

		entry = dict(app)
		if app_name in APP_TITLE_OVERRIDES:
			entry["title"] = APP_TITLE_OVERRIDES[app_name]

		filtered.append(entry)

	filtered.sort(key=lambda entry: CORE_APP_ORDER.get(entry.get("name"), 100))

	return [
		{
			"name": "all_apps",
			"logo": "/assets/frappe/images/frappe-framework-logo.svg",
			"title": "All Apps",
			"route": "/desk",
		},
		*filtered,
	]
