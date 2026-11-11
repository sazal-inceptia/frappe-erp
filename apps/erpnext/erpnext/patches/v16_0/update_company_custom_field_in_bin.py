import frappe


def execute():
	frappe.reload_doc("stock", "doctype", "bin")

	if frappe.db.db_type == "postgres":
		frappe.db.sql(
			"""
        UPDATE `tabBin` b
        SET company = w.company
        FROM `tabWarehouse` w
        WHERE b.warehouse = w.name
        AND (b.company IS NULL OR b.company = '')
    """
		)
	else:
		frappe.db.sql(
			"""
        UPDATE `tabBin` b
        INNER JOIN `tabWarehouse` w ON b.warehouse = w.name
        SET b.company = w.company
        WHERE b.company IS NULL OR b.company = ''
    """
		)
