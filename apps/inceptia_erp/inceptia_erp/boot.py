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
	},
	"accounting": {
		"System Manager",
		"Accounts Manager",
		"Accounts User",
	},
	"crm": {
		"System Manager",
		"Sales Manager",
		"Sales User",
	},
	"selling": {
		"System Manager",
		"Sales Manager",
		"Sales User",
		"Accounts Manager",
		"Accounts User",
	},
	"buying": {
		"System Manager",
		"Purchase Manager",
		"Purchase User",
		"Accounts Manager",
		"Accounts User",
	},
	"stock": {
		"System Manager",
		"Stock Manager",
		"Stock User",
		"Purchase Manager",
		"Sales Manager",
	},
	"projects": {
		"System Manager",
		"Projects Manager",
		"Projects User",
	},
	"tender": {
		"System Manager",
		"Sales Manager",
		"Sales User",
		"Purchase Manager",
		"Purchase User",
	},
	"hrms": {
		"System Manager",
		"HR Manager",
		"HR User",
		"Employee",
	},
	"lending": {
		"System Manager",
		"Loan Manager",
		"Loan Officer",
		"Accounts Manager",
		"Employee",
	},
	"helpdesk": {
		"System Manager",
		"Support Team",
		"Agent",
		"Agent Manager",
		"Employee",
	},
	"insights": {
		"System Manager",
		"Insights User",
		"Accounts Manager",
		"Projects Manager",
		"HR Manager",
	},
	"vat_compliance": {
		"System Manager",
		"Accounts Manager",
		"Accounts User",
	},
	"print_designer": {
		"System Manager",
		"Accounts Manager",
		"Sales Manager",
		"HR Manager",
	},
	"frappe": {
		"System Manager",
	},
}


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

	for app in app_data:
		app_name = app.get("app_name")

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

	app_data.sort(key=lambda entry: entry.get("sequence_id") or 100)

	module_sidebars = bootinfo.get("module_sidebars") or {}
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

	filtered = []
	for app in _core_get_apps() or []:
		app_name = app.get("name")
		if app_name in HIDDEN_SUBMODULE_APPS:
			continue

		allowed_roles = APP_ALLOWED_ROLES.get(app_name)
		if allowed_roles and not is_admin and not (user_roles & allowed_roles):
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
