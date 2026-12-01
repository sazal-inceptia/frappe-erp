frappe.ui.form.on("Tender", {
	refresh(frm) {
		if (frm.is_new()) return;

		if (frm.doc.tender_type === "Selling (Bid Participation)") {
			frm.add_custom_button(__("Create Quotation"), () => {
				frappe.call({
					method: "inceptia_erp.inceptia_erp.doctype.tender.tender.create_quotation_from_tender",
					args: { tender_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.set_route("Form", "Quotation", r.message);
						}
					},
				});
			}, __("Create"));

			frm.add_custom_button(__("Create Sales Order"), () => {
				frappe.call({
					method: "inceptia_erp.inceptia_erp.doctype.tender.tender.create_sales_order_from_tender",
					args: { tender_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.set_route("Form", "Sales Order", r.message);
						}
					},
				});
			}, __("Create"));
		}

		if (frm.doc.tender_type === "Buying (Vendor Tender)") {
			frm.add_custom_button(__("Create Purchase Order"), () => {
				frappe.call({
					method: "inceptia_erp.inceptia_erp.doctype.tender.tender.create_purchase_order_from_tender",
					args: { tender_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.set_route("Form", "Purchase Order", r.message);
						}
					},
				});
			}, __("Create"));
		}
	},
});
