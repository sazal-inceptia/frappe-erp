import frappe


def execute():
	# Update the reference_name, reference_doctype fields for Serial No where it is null

	if not frappe.db.has_column("Serial and Batch Bundle", "posting_date"):
		return

	sabb = frappe.qb.DocType("Serial and Batch Bundle")
	sabb_entry = frappe.qb.DocType("Serial and Batch Entry")
	serial_no = frappe.qb.DocType("Serial No").as_("sn")

	if frappe.db.db_type == "postgres":
		frappe.db.sql(
			"""
			UPDATE "tabSerial No" sn
			SET reference_name = sn.purchase_document_no,
			    reference_doctype = sabb.voucher_type,
			    posting_date = sabb.posting_date
			FROM "tabSerial and Batch Entry" sabb_entry, "tabSerial and Batch Bundle" sabb
			WHERE sabb_entry.serial_no = sn.name
			  AND sabb.name = sabb_entry.parent
			  AND sabb.voucher_no = sn.purchase_document_no
			  AND sabb.is_cancelled = 0
			  AND sabb_entry.docstatus = 1
			"""
		)
	else:
		query = (
			frappe.qb.update(serial_no)
			.join(sabb_entry)
			.on(sabb_entry.serial_no == serial_no.name)
			.join(sabb)
		.on(sabb.name == sabb_entry.parent)
			.set(serial_no.reference_name, serial_no.purchase_document_no)
			.set(serial_no.reference_doctype, sabb.voucher_type)
			.set(serial_no.posting_date, sabb.posting_date)
			.where(
				(sabb.voucher_no == serial_no.purchase_document_no)
				& (sabb.is_cancelled == 0)
				& (sabb_entry.docstatus == 1)
			)
		)
		query.run()
