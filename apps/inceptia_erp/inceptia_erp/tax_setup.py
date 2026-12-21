"""Idempotent commercial VAT & Tax setup for Inceptia ERP."""

import frappe


def setup_inceptia_tax_defaults(company=None):
	"""Ensure standard VAT accounts, categories, templates, withholding, and rules exist."""
	if not company:
		company = frappe.defaults.get_global_default("company")
	if not company:
		companies = frappe.get_all("Company", pluck="name", limit=1)
		company = companies[0] if companies else None
	if not company:
		return

	abbr = frappe.db.get_value("Company", company, "abbr")
	duties_group = f"Duties and Taxes - {abbr}"
	tax_assets_group = f"Tax Assets - {abbr}"
	if not frappe.db.exists("Account", duties_group) or not frappe.db.exists("Account", tax_assets_group):
		return

	accounts = [
		{"account_name": "Output VAT", "parent_account": duties_group, "account_type": "Tax", "tax_rate": 15.0},
		{"account_name": "Input VAT", "parent_account": tax_assets_group, "account_type": "Tax", "tax_rate": 15.0},
		{"account_name": "TDS Payable", "parent_account": duties_group, "account_type": "Tax", "tax_rate": 10.0},
		{"account_name": "VDS Payable", "parent_account": duties_group, "account_type": "Tax", "tax_rate": 15.0},
	]
	for a in accounts:
		full_name = f"{a['account_name']} - {abbr}"
		if not frappe.db.exists("Account", full_name):
			frappe.get_doc({"doctype": "Account", "company": company, "is_group": 0, **a}).insert(
				ignore_permissions=True
			)

	for cat in ["Standard Rated", "Reduced Rated", "Zero Rated", "Exempt"]:
		if not frappe.db.exists("Tax Category", cat):
			frappe.get_doc({"doctype": "Tax Category", "title": cat}).insert(ignore_permissions=True)

	for title, tcat, rate, is_def, desc in [
		("Inceptia Standard VAT 15%", "Standard Rated", 15.0, 1, "Output VAT 15%"),
		("Inceptia Zero Rated VAT 0%", "Zero Rated", 0.0, 0, "Zero Rated VAT 0%"),
	]:
		name = f"{title} - {abbr}"
		if not frappe.db.exists("Sales Taxes and Charges Template", name):
			frappe.get_doc(
				{
					"doctype": "Sales Taxes and Charges Template",
					"title": title,
					"company": company,
					"tax_category": tcat,
					"is_default": is_def,
					"taxes": [
						{
							"charge_type": "On Net Total",
							"account_head": f"Output VAT - {abbr}",
							"description": desc,
							"rate": rate,
						}
					],
				}
			).insert(ignore_permissions=True)

	for title, tcat, rate, is_def, desc in [
		("Inceptia Input VAT 15%", "Standard Rated", 15.0, 1, "Input VAT 15%"),
		("Inceptia Zero Rated Purchase VAT 0%", "Zero Rated", 0.0, 0, "Zero Rated Purchase VAT 0%"),
	]:
		name = f"{title} - {abbr}"
		if not frappe.db.exists("Purchase Taxes and Charges Template", name):
			frappe.get_doc(
				{
					"doctype": "Purchase Taxes and Charges Template",
					"title": title,
					"company": company,
					"tax_category": tcat,
					"is_default": is_def,
					"taxes": [
						{
							"charge_type": "On Net Total",
							"account_head": f"Input VAT - {abbr}",
							"description": desc,
							"rate": rate,
						}
					],
				}
			).insert(ignore_permissions=True)

	for title, rate in [
		("Inceptia VAT 15%", 15.0),
		("Inceptia VAT 5%", 5.0),
		("Inceptia VAT 0% (Exempt)", 0.0),
	]:
		name = f"{title} - {abbr}"
		if not frappe.db.exists("Item Tax Template", name):
			frappe.get_doc(
				{
					"doctype": "Item Tax Template",
					"title": title,
					"company": company,
					"taxes": [
						{"tax_type": f"Output VAT - {abbr}", "tax_rate": rate},
						{"tax_type": f"Input VAT - {abbr}", "tax_rate": rate},
					],
				}
			).insert(ignore_permissions=True)

	for cat_name, rate, acc in [
		("TDS - Professional Services 10%", 10.0, f"TDS Payable - {abbr}"),
		("VDS - Standard VAT Withholding 15%", 15.0, f"VDS Payable - {abbr}"),
	]:
		if not frappe.db.exists("Tax Withholding Category", cat_name):
			frappe.get_doc(
				{
					"doctype": "Tax Withholding Category",
					"name": cat_name,
					"category_name": cat_name,
					"round_off_tax_amount": 1,
					"rates": [
						{
							"from_date": "2026-01-01",
							"to_date": "2026-12-31",
							"tax_withholding_rate": rate,
							"single_threshold": 0,
							"cumulative_threshold": 0,
						}
					],
					"accounts": [{"company": company, "account": acc}],
				}
			).insert(ignore_permissions=True)

	frappe.db.commit()
