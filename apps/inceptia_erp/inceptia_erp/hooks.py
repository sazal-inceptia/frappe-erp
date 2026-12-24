from pathlib import Path

_PUBLIC_DIR = Path(__file__).resolve().parent / "public"


def _asset_url(rel_path: str) -> str:
	file_path = _PUBLIC_DIR / rel_path
	version = int(file_path.stat().st_mtime) if file_path.exists() else 1
	return f"/assets/inceptia_erp/{rel_path}?v={version}"


app_name = "inceptia_erp"
app_title = "Inceptia ERP"
app_publisher = "Inceptia Technologies Limited"
app_description = "Commercial extensions for Inceptia ERP"
app_email = "engineering@inceptia.tech"
app_license = "GPL-3.0"

app_logo_url = "/assets/inceptia_erp/images/inceptia-logo.svg"

app_include_css = _asset_url("css/inceptia_desk.css")
app_include_js = _asset_url("js/inceptia_desk.js")
web_include_css = _asset_url("css/inceptia_web.css")

add_to_apps_screen = [
	{
		"name": "inceptia_erp",
		"logo": "/assets/inceptia_erp/images/inceptia-logo.svg",
		"title": "Inceptia Executive",
		"route": "/desk/inceptia-executive",
		"sequence_id": 1,
	},
	{
		"name": "tender",
		"logo": "/assets/inceptia_erp/images/tender-logo.svg",
		"title": "Tender",
		"route": "/desk/tender-management",
		"sequence_id": 8,
	},
]

after_install = "inceptia_erp.install.after_install"
after_migrate = ["inceptia_erp.install.after_migrate"]
boot_session = "inceptia_erp.boot.boot_session"
before_request = ["inceptia_erp.boot.redirect_to_accounting_hub"]
on_session_creation = "inceptia_erp.boot.on_session_creation"
override_whitelisted_methods = {
	"frappe.apps.get_apps": "inceptia_erp.boot.get_apps",
}

page_renderer = ["inceptia_erp.adms.ADMSPageRenderer"]

scheduler_events = {
	"daily": [
		"inceptia_erp.inceptia_erp.doctype.tender.tender.send_tender_expiry_and_deadline_alerts",
	],
}

fixtures = [
	{"dt": "Role", "filters": [["name", "=", "Boss Demo"]]},
	{"dt": "Custom DocPerm", "filters": [["role", "=", "Boss Demo"]]},
	{
		"dt": "Number Card",
		"filters": [
			[
				"name",
				"in",
				[
					"Total Outgoing Bills",
					"Inceptia Total Sales",
					"Inceptia Total Purchases",
					"Inceptia Operational Expenses",
					"Inceptia Open Tasks",
					"Inceptia Active Employees",
					"Inceptia Sanctioned Loans",
				],
			]
		],
	},
	{"dt": "Workspace", "filters": [["module", "=", "Inceptia ERP"]]},
	{
		"dt": "Custom Field",
		"filters": [
			["dt", "=", "Task"],
			["fieldname", "in", ["custom_checklist_section", "custom_checklist"]],
		],
	},
]
