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

		if app_name in HIDDEN_SUBMODULE_APPS:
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

	if is_boss_demo:
		bootinfo["dock"] = {}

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
			tender_links = {"Tender Management", "Tender", "Tender Pipeline and Win Loss", "Tender Comparative Statement", "Tender Security Expiry"}
			inceptia_sidebar["items"] = [
				item
				for item in inceptia_sidebar["items"]
				if not (item.get("link_type") == "Dashboard" and item.get("link_to") == "Inceptia Executive")
				and item.get("link_to") not in tender_links
			]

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


@frappe.whitelist()
def get_apps():
	"""Return filtered, renamed, and role-scoped apps for SPA Apps switchers (Helpdesk/Insights)."""
	from frappe.apps import get_apps as _core_get_apps

	user = frappe.session.user
	user_roles = set(frappe.get_roles(user))
	is_admin = user == "Administrator" or "System Manager" in user_roles
	is_boss_demo = not is_admin and "Boss Demo" in user_roles
	blocked_modules = _get_blocked_modules(user, is_admin)

	filtered = []
	for app in _core_get_apps() or []:
		app_name = app.get("name")
		if app_name in HIDDEN_SUBMODULE_APPS:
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
