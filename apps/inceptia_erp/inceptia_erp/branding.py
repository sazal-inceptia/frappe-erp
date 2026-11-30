"""White-label branding setup for INCEPTIA ERP."""

import frappe

INCEPTIA_LOGO = "/assets/inceptia_erp/images/inceptia-logo.svg"


def setup_inceptia_branding():
	"""Configure INCEPTIA ERP branding across Website, Navbar, and System Settings."""
	ws = frappe.get_single("Website Settings")
	ws.app_name = "INCEPTIA ERP"
	ws.title_prefix = "INCEPTIA ERP"
	ws.app_logo = INCEPTIA_LOGO
	ws.splash_image = INCEPTIA_LOGO
	ws.favicon = INCEPTIA_LOGO
	ws.brand_html = (
		f'<span style="display:inline-flex;align-items:center;gap:8px;font-weight:700;">'
		f'<img src="{INCEPTIA_LOGO}" alt="INCEPTIA ERP" style="height:24px;width:24px;border-radius:6px;">'
		f"<span>INCEPTIA ERP</span></span>"
	)
	ws.copyright = "Inceptia Technologies Limited"
	ws.footer_powered = "Powered by INCEPTIA ERP"
	ws.hide_footer_signup = 1
	ws.save(ignore_permissions=True)

	ns = frappe.get_single("Navbar Settings")
	ns.app_logo = INCEPTIA_LOGO
	ns.save(ignore_permissions=True)

	ss = frappe.get_single("System Settings")
	ss.app_name = "INCEPTIA ERP"
	ss.disable_standard_email_footer = 1
	ss.email_footer_address = "Inceptia Technologies Limited &bull; INCEPTIA ERP"
	ss.save(ignore_permissions=True)

	frappe.db.commit()
