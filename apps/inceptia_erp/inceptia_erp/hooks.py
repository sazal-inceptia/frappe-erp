app_name = "inceptia_erp"
app_title = "Inceptia ERP"
app_publisher = "Inceptia Technologies Limited"
app_description = "Commercial extensions for Inceptia ERP"
app_email = "engineering@inceptia.tech"
app_license = "GPL-3.0"

app_logo_url = "/assets/inceptia_erp/images/inceptia-logo.svg"

app_include_css = "/assets/inceptia_erp/css/inceptia_desk.css"
web_include_css = "/assets/inceptia_erp/css/inceptia_web.css"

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
boot_session = "inceptia_erp.boot.boot_session"
override_whitelisted_methods = {
	"frappe.apps.get_apps": "inceptia_erp.boot.get_apps",
}

page_renderer = ["inceptia_erp.adms.ADMSPageRenderer"]

scheduler_events = {
	"daily": [
		"inceptia_erp.inceptia_erp.doctype.tender.tender.send_tender_expiry_and_deadline_alerts",
	],
}
