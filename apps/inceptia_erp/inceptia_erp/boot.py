"""Boot session customizations for Inceptia ERP clean Desk layout."""

import frappe

HIDDEN_SUBMODULE_APPS = {
	"accounting",
	"selling",
	"buying",
	"stock",
	"manufacturing",
	"assets",
	"projects",
	"crm",
	"recruitment",
	"performance",
	"payroll",
	"expense",
	"telephony",
}

CORE_APP_ORDER = {
	"inceptia_erp": 1,
	"erpnext": 2,
	"hrms": 3,
	"lending": 4,
	"helpdesk": 5,
	"insights": 6,
	"vat_compliance": 7,
	"print_designer": 8,
	"frappe": 1000,
}

APP_ALLOWED_ROLES = {
	"inceptia_erp": {
		"System Manager",
		"Accounts Manager",
		"Accounts User",
		"HR Manager",
		"Projects Manager",
	},
	"erpnext": {
		"System Manager",
		"Accounts Manager",
		"Accounts User",
		"Sales Manager",
		"Sales User",
		"Purchase Manager",
		"Purchase User",
		"Stock Manager",
		"Stock User",
		"Projects Manager",
		"Projects User",
		"Manufacturing Manager",
		"Manufacturing User",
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

		if app_name == "erpnext":
			app["app_title"] = "Core ERP"
		elif app_name == "lending":
			app["app_title"] = "Loan Management"
			if not app.get("dock"):
				app["dock"] = [
					{"link_type": "Sidebar", "link_to": "Loan Management", "url": None, "icon": "wallet-soft", "title": "Loan Management"},
					{"link_type": "Sidebar", "link_to": "Loan Origination", "url": None, "icon": "quality-seal-soft", "title": "Loan Origination"},
				]
		elif app_name == "vat_compliance":
			app["app_title"] = "VAT Compliance"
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

	inceptia_sidebar = (bootinfo.get("module_sidebars") or {}).get("Inceptia ERP")
	if inceptia_sidebar and inceptia_sidebar.get("items"):
		inceptia_sidebar["items"] = [
			item
			for item in inceptia_sidebar["items"]
			if not (item.get("link_type") == "Dashboard" and item.get("link_to") == "Inceptia Executive")
		]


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
		if app_name == "erpnext":
			entry["title"] = "Core ERP"
		elif app_name == "lending":
			entry["title"] = "Loan Management"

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
